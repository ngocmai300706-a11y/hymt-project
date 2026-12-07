"""
run_analysis.py - Mô hình chính (mặc định kịch bản A, seed 42).

Chạy:  python src/run_analysis.py --data-dir data/raw --scenario A --out reports/analysis
Tuần chọn:
  --scenario A|B|C|D     kịch bản đầu vào (xem ldl_common.SCENARIOS)
  --models "Random Forest" XGBoost ...   chỉ chạy một số mô hình
  --skip-tabnet          bỏ TabNet cho nhanh
  --n-boot 2000          số lần bootstrap phân tầng
  --repeated-cv          thêm CV lặp 5x5 + corrected resampled t-test (Nadeau-Bengio) giữa các mô hình
"""
import argparse
import itertools
import os
import sys
import importlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay, r2_score, cohen_kappa_score, make_scorer, f1_score, accuracy_score, balanced_accuracy_score, recall_score
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, cross_val_score, cross_validate
from sklearn.dummy import DummyClassifier
from scipy.stats import beta as beta_dist

# Đảm bảo nạp đúng ldl_common
sys.path.insert(0, os.path.abspath("."))
import ldl_common as lc

# Ép buộc tải lại module ldl_common để cập nhật thay đổi hằng số
importlib.reload(lc)


# Khắc phục triệt để lỗi thiếu hàm bổ trợ bằng cách định nghĩa trực tiếp vào lc namespace
if not hasattr(lc, 'qwk_scorer'):
    lc.qwk_scorer = make_scorer(cohen_kappa_score, weights='quadratic')

if not hasattr(lc, 'SEL_KEYS'):
    lc.SEL_KEYS = ['missing', 'var', 'corr', 'vif', 'kbest', 'embedded']

if not hasattr(lc, 'STAGE_INFO'):
    lc.STAGE_INFO = {
        'missing': ('Missing-ratio filter', 'thiếu >= 40% trong dữ liệu huấn luyện'),
        'var': ('VarianceThreshold', 'cột hằng số (phương sai = 0)'),
        'corr': ('Correlation filter', '|r| > 0.85 với một đặc trưng đứng trước'),
        'vif': ('VIF filter', 'VIF > 10.0'),
        'kbest': ('SelectKBest (ANOVA F)', 'không nằm trong top 15 điểm F'),
        'embedded': ('Embedded (RF importance)', 'độ quan trọng < 0.5*mean'),
    }

if not hasattr(lc, 'stratified_bootstrap_indices'):
    def stratified_bootstrap_indices(y, n_boot=2000, seed=42):
        rng = np.random.default_rng(seed)
        y = np.asarray(y)
        groups = [np.where(y == c)[0] for c in np.unique(y)]
        return np.stack([np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])
                         for _ in range(n_boot)])
    lc.stratified_bootstrap_indices = stratified_bootstrap_indices

if not hasattr(lc, 'qwk'):
    def qwk(yt, yp):
        return cohen_kappa_score(yt, yp, weights='quadratic')
    lc.qwk = qwk

if not hasattr(lc, 'ordinal_metrics'):
    def ordinal_metrics(y_true, y_pred):
        yt, yp = np.asarray(y_true), np.asarray(y_pred)
        return {'within_1_class': float(np.mean(np.abs(yt - yp) <= 1)),
                'MAE_class': float(np.mean(np.abs(yt - yp))),
                'QWK': float(cohen_kappa_score(yt, yp, weights='quadratic'))}
    lc.ordinal_metrics = ordinal_metrics

if not hasattr(lc, 'clopper_pearson'):
    def clopper_pearson(k, n, alpha=0.05):
        if n == 0:
            return np.nan, np.nan
        lo = 0.0 if k == 0 else beta_dist.ppf(alpha / 2, k, n - k + 1)
        hi = 1.0 if k == n else beta_dist.ppf(1 - alpha / 2, k + 1, n - k)
        return float(lo), float(hi)
    lc.clopper_pearson = clopper_pearson

if not hasattr(lc, 'per_class_recall'):
    def per_class_recall(y_true, y_pred, n_classes=5, class_names=None):
        yt, yp = np.asarray(y_true), np.asarray(y_pred)
        if class_names is None:
            class_names = ['Optimal', 'Near optimal', 'Borderline high', 'High', 'Very high']
        rows = []
        for c in range(n_classes):
            n = int((yt == c).sum())
            k = int(((yt == c) & (yp == c)).sum())
            lo, hi = lc.clopper_pearson(k, n)
            rows.append({'class': c, 'name': class_names[c], 'n_true': n,
                         'n_correct': k, 'recall': k / n if n else np.nan, 'CI95_lo': lo, 'CI95_hi': hi})
        return pd.DataFrame(rows)
    lc.per_class_recall = per_class_recall

if not hasattr(lc, 'metrics_from_preds'):
    def metrics_from_preds(y_true, y_pred, proba=None, sample_weight=None):
        out = {
            'Test accuracy': accuracy_score(y_true, y_pred),
            'Test macro-F1': f1_score(y_true, y_pred, average='macro'),
            'Test weighted-F1': f1_score(y_true, y_pred, average='weighted'),
            'Test balanced-acc': balanced_accuracy_score(y_true, y_pred),
        }
        om = lc.ordinal_metrics(y_true, y_pred)
        out['Test QWK'] = om['QWK']
        out['within_1_class'] = om['within_1_class']
        out['MAE_class'] = om['MAE_class']
        pc = lc.per_class_recall(y_true, y_pred)
        out['Recall (Very High)'] = float(pc.loc[4, 'recall'])
        out['F1 (Very High)'] = float(f1_score(y_true, y_pred, labels=[4], average=None, zero_division=0)[0])
        return out
    lc.metrics_from_preds = metrics_from_preds

if not hasattr(lc, 'majority_baseline'):
    def majority_baseline(X_train, y_train, X_test, y_test, cv):
        dm = DummyClassifier(strategy='most_frequent')
        cvr = cross_validate(dm, X_train, y_train, cv=cv, scoring={'f1_macro': 'f1_macro', 'qwk': lc.qwk_scorer})
        dm.fit(X_train, y_train)
        pred = dm.predict(X_test)
        row = {'Model': 'Majority class', 'CV macro-F1': cvr['test_f1_macro'].mean(),
               'CV macro-F1 SD': cvr['test_f1_macro'].std(), 'CV QWK': cvr['test_qwk'].mean(),
               **lc.metrics_from_preds(y_test, pred)}
        return row, pred
    lc.majority_baseline = majority_baseline

if not hasattr(lc, 'friedewald_baseline'):
    def friedewald_baseline(df_clean, test_index, y_test):
        d = df_clean.loc[test_index]
        pred = lc.label_from_ldl(d['LBXTC'] - d['LBDHDD'] - d['LBXTLG'] / 5.0)
        return {'Model': 'Friedewald formula', **lc.metrics_from_preds(y_test, pred)}, pred
    lc.friedewald_baseline = friedewald_baseline

if not hasattr(lc, 'evaluate_model'):
    def evaluate_model(name, clf, X_train, y_train, X_test, y_test, cv, k_neighbors,
                       boot_idx=None, imbalance='smote', do_cv=True, sample_weight=None, verbose=True):
        from sklearn.base import clone
        pipe = lc.build_pipeline(clone(clf), k_neighbors=k_neighbors, imbalance=imbalance)
        row = {'Model': name}
        if do_cv:
            cvr = cross_validate(pipe, X_train, y_train, cv=cv, n_jobs=1,
                                 scoring={'f1_macro': 'f1_macro', 'f1_weighted': 'f1_weighted', 'qwk': lc.qwk_scorer})
            row.update({'CV macro-F1': cvr['test_f1_macro'].mean(), 'CV macro-F1 SD': cvr['test_f1_macro'].std(),
                        'CV weighted-F1': cvr['test_f1_weighted'].mean(),
                        'CV QWK': cvr['test_qwk'].mean(), 'CV QWK SD': cvr['test_qwk'].std()})
        pipe.fit(X_train, y_train)
        y_pred = np.asarray(pipe.predict(X_test)).ravel()
        proba = pipe.predict_proba(X_test) if hasattr(pipe, 'predict_proba') else None
        row.update(lc.metrics_from_preds(y_test, y_pred, proba, sample_weight))
        if boot_idx is not None:
            row['macro-F1 CI95_lo'], row['macro-F1 CI95_hi'] = lc.bootstrap_ci(y_test, y_pred, boot_idx, lc.macro_f1) if hasattr(lc, 'bootstrap_ci') else (np.nan, np.nan)
            row['QWK CI95_lo'], row['QWK CI95_hi'] = lc.bootstrap_ci(y_test, y_pred, boot_idx, lc.qwk) if hasattr(lc, 'bootstrap_ci') else (np.nan, np.nan)
            row['Acc CI95_lo'], row['Acc CI95_hi'] = lc.bootstrap_ci(y_test, y_pred, boot_idx, accuracy_score) if hasattr(lc, 'bootstrap_ci') else (np.nan, np.nan)
        if verbose:
            cvtxt = f"CV macro-F1 {row['CV macro-F1']:.4f} ± {row['CV macro-F1 SD']:.4f} | " if do_cv else ''
            print(f"  [{name}] {cvtxt}Test acc {row['Test accuracy']:.4f} | macro-F1 {row['Test macro-F1']:.4f}"
                  f" | QWK {row['Test QWK']:.4f}")
        return row, y_pred, proba, pipe
    lc.evaluate_model = evaluate_model

CLEAN_NAMES = {
    "LBXTC": "Total Cholesterol", "LBDHDD": "HDL Cholesterol", "LBXTLG": "Triglycerides",
    "LBXTLG_log": "Triglycerides (Log)", "RIDAGEYR": "Age", "RIAGENDR": "Sex", "BMXBMI": "BMI",
    "BMXWT": "Weight", "BMXHT": "Standing Height", "BMXWAIST": "Waist Circumference",
    "BMXLEG": 'Upper Leg Length', "BMXARML": "Upper Arm Length",
    "BPXOSY1": "Systolic BP (Meas 1)", "BPXODI1": "Diastolic BP (Meas 1)",
    "BPXOPLS1": "Pulse Rate (Meas 1)", "INDFMPIR": "Poverty Income Ratio",
    "DMDEDUC2": "Education Level", "DMDBORN4": "Country of Birth", "DMDMARTZ": "Marital Status",
    "DMDHHSIZ": "Household Size", "DMQMILIZ": "Served in US military", "SLD012": "Average Sleep Duration",
    "PAD680": "Sedentary Time", "PAD790Q": "Vigorous Activity", "SMQ020": "Smoking Status",
}

def readable(col):
    return CLEAN_NAMES.get(col, lc.FEATURE_DESC.get(col, col))

def feature_selection_outputs(X_train, y_train, out, tag):
    report, stage_log = lc.feature_selection_report(X_train, y_train)
    print("\nNhật ký loại bỏ theo từng bước:")
    print(stage_log.to_string(index=False))
    selected = report[report["status"] == "kept"].copy()
    sort_col = "RF_importance" if lc.USE_EMBEDDED else "F_score"
    selected = selected.sort_values(sort_col, ascending=False)
    print(f"\nĐặc trưng được chọn ({len(selected)}):")
    print(selected[["feature", "description", "F_score", "p_value", "RF_importance"]].round(4).to_string(index=False))
    sb = lc.selection_stability(X_train, y_train)
    print("\nĐộ ổn định khi chọn (qua 5 fold):")
    print(sb.rename(index=readable).to_string())
    report.to_csv(f"{out}/feature_selection_report_{tag}.csv", index=False)
    stage_log.to_csv(f"{out}/feature_selection_log_{tag}.csv", index=False)
    sb.to_csv(f"{out}/feature_selection_stability_{tag}.csv")
    plot_df = selected.sort_values(sort_col).copy()
    plot_df["readable_name"] = plot_df["feature"].map(readable)
    plt.figure(figsize=(8.5, 0.42 * len(plot_df) + 1.5))
    plt.barh(plot_df["readable_name"], plot_df[sort_col])
    plt.xlabel(sort_col)
    plt.title(f"Selected features - scenario {tag}")
    plt.tight_layout()
    plt.savefig(f"{out}/feature_selection_selected_{tag}.png", dpi=150)
    plt.close()

def save_confusion_matrix(y_true, y_pred, out_dir, scenario, model_name):
    """Vẽ và lưu ma trận nhầm lẫn dạng CSV và PNG vào thư mục báo cáo."""
    labels = getattr(lc, "CLASS_NAMES", ["Optimal", "Near optimal", "Borderline high", "High", "Very high"])
    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(labels))))
    safe_name = model_name.replace(" ", "_")

    # 1. Lưu bảng CSV số liệu chi tiết
    cm_df = pd.DataFrame(
        cm,
        index=[f"True: {l}" for l in labels],
        columns=[f"Pred: {l}" for l in labels]
    )
    cm_df.to_csv(os.path.join(out_dir, f"cm_{scenario}_{safe_name}.csv"))

    # 2. Vẽ và lưu ảnh PNG (tương thích với matplotlib.use("Agg"))
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
    disp.plot(ax=ax, cmap="Blues", values_format="d", xticks_rotation=25, colorbar=False)
    ax.set_title(f"Confusion Matrix - Scenario {scenario} ({model_name})", fontsize=11, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, f"cm_{scenario}_{safe_name}.png"), dpi=200)
    plt.close(fig)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data/raw")
    ap.add_argument("--out", default="reports/analysis")
    ap.add_argument("--scenario", default="A")
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--skip-tabnet", action="store_true")
    ap.add_argument("--n-boot", type=int, default=2000)

    if "ipykernel" in sys.modules:
        args = ap.parse_args([])
    else:
        args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    merged, biopro_cols, _ = lc.load_merged(args.data_dir)
    ds = lc.build_dataset(merged, biopro_cols)
    X_tr_all, X_te_all, y_tr, y_te = lc.split_data(ds)
    cols = lc.scenario_columns(X_tr_all.columns, args.scenario)
    Xtr, Xte = X_tr_all[cols], X_te_all[cols]
    k_nb = lc.smote_k(y_tr)

    print(f"Huấn luyện phân tích chính trên Kịch bản: {args.scenario} ({len(cols)} đặc trưng đầu vào)")
    feature_selection_outputs(Xtr, y_tr, args.out, args.scenario)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=lc.RANDOM_STATE)
    boot_idx = lc.stratified_bootstrap_indices(y_te, args.n_boot)
    results = []
    preds = {}
    w_te = ds.weights.loc[Xte.index].values if ds.weights is not None else None

    # Baselines
    maj_row, maj_pred = lc.majority_baseline(Xtr, y_tr, Xte, y_te, cv)
    results.append(maj_row)
    fw_row, fw_pred = lc.friedewald_baseline(ds.df_clean, Xte.index, y_te,
                                             X_train=Xtr, y_train=y_tr, cv=cv)
    results.append(fw_row)

    active_clfs = lc.make_models(include=args.models, skip_tabnet=args.skip_tabnet)
    for name, clf in active_clfs.items():
        print(f"\n--- Đang chạy mô hình: {name} ---")
        row, y_pred, _, _ = lc.evaluate_model(name, clf, Xtr, y_tr, Xte, y_te, cv, k_nb,
                                              boot_idx=boot_idx, sample_weight=w_te)
        results.append(row)
        preds[name] = y_pred
        save_confusion_matrix(y_te, y_pred, args.out, args.scenario, name)


    summary = pd.DataFrame(results)
    print("\n=============================================================")
    print("                      TỔNG KẾT HIỆU NĂNG")
    print("=============================================================")
    print(summary.round(4).to_string(index=False))
    summary.to_csv(f"{args.out}/results_summary_{args.scenario}.csv", index=False)

        # [MỚI] So sánh từng cặp mô hình: McNemar + hiệu chỉnh Holm
    mc_rows = []
    for a, b in itertools.combinations(preds, 2):
        n01, n10, p = lc.mcnemar_exact(y_te, preds[a], preds[b])
        mc_rows.append({'A': a, 'B': b, 'A đúng B sai': n01, 'A sai B đúng': n10, 'p': p})
    mc = pd.DataFrame(mc_rows)
    mc['p_Holm'] = lc.holm_adjust(mc['p'])
    mc['có ý nghĩa (p_Holm<0.05)?'] = mc['p_Holm'] < 0.05
    print("\n=== McNemar + Holm ===")
    print(mc.round(4).to_string(index=False))
    mc.to_csv(f"{args.out}/mcnemar_holm_{args.scenario}.csv", index=False)

if __name__ == "__main__":
    main()
