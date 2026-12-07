"""
run_ablation.py - Kịch bản A/B/C (+ D: lipid-only cho H2), phân tích độ nhạy và lưu Confusion Matrix.
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, ConfusionMatrixDisplay
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline

import ldl_common as lc


def get_scenario_cols(all_cols, sc):
    """Lọc đặc trưng chính xác cho từng kịch bản A, B, C, D."""
    tc_prefixes = getattr(lc, 'TC_PREFIX', ('LBXTC', 'LBDTC', 'LBXSCH', 'LBDSCH'))
    hdl_prefixes = getattr(lc, 'HDL_PREFIX', ('LBDHDD', 'LBDHDI'))
    tg_prefixes = getattr(lc, 'TG_PREFIX', ('LBXTLG', 'LBDTLG', 'LBXSTR', 'LBDSTR'))
    all_lipid_prefixes = tc_prefixes + hdl_prefixes + tg_prefixes

    if sc == 'A':
        return list(all_cols)
    elif sc == 'B':
        return [c for c in all_cols if not c.startswith(tg_prefixes)]
    elif sc == 'C':
        return [c for c in all_cols if not c.startswith(all_lipid_prefixes)]
    elif sc == 'D':
        return [c for c in all_cols if c.startswith(all_lipid_prefixes)]
    else:
        raise ValueError(f"Kịch bản không hợp lệ: {sc}")


def save_confusion_matrix(y_true, y_pred, out_dir, scenario, model_name):
    """Vẽ và lưu ma trận nhầm lẫn dạng CSV và PNG vào thư mục báo cáo."""
    labels = getattr(lc, 'CLASS_NAMES', ['Optimal', 'Near optimal', 'Borderline high', 'High', 'Very high'])
    cm = confusion_matrix(y_true, y_pred, labels=list(range(len(labels))))
    safe_name = model_name.replace(' ', '_')

    # 1. Lưu bảng CSV số liệu
    cm_df = pd.DataFrame(
        cm,
        index=[f'True: {l}' for l in labels],
        columns=[f'Pred: {l}' for l in labels]
    )
    cm_df.to_csv(os.path.join(out_dir, f'cm_{scenario}_{safe_name}.csv'))

    # 2. Vẽ và lưu biểu đồ PNG
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
    disp.plot(ax=ax, cmap='Blues', values_format='d', xticks_rotation=25, colorbar=False)
    ax.set_title(f'Confusion Matrix - Scenario {scenario} ({model_name})', fontsize=11, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, f'cm_{scenario}_{safe_name}.png'), dpi=200)
    plt.close(fig)


def run_scenarios(ds, split, scenarios, model_names, skip_tabnet, n_boot, out_dir):
    X_train_all, X_test_all, y_train, y_test = split
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=lc.RANDOM_STATE)
    boot_idx = lc.stratified_bootstrap_indices(y_test, n_boot)
    k_nb = lc.smote_k(y_train)
    rows, preds = [], {}

    sc_desc = {
        'A': 'Đầy đủ (Lipid + Non-invasive)',
        'B': 'Non-invasive + TC/HDL (không TG)',
        'C': 'Chỉ Non-invasive (không lipid)',
        'D': 'Chỉ Lipid (TC, HDL, TG)'
    }

    for sc in scenarios:
        cols = get_scenario_cols(X_train_all.columns, sc)
        Xtr, Xte = X_train_all[cols], X_test_all[cols]
        desc = getattr(lc, 'SCENARIOS', {}).get(sc, {}).get('desc', sc_desc.get(sc, sc))
        print('\n' + '=' * 70)
        print(f'  SCENARIO {sc}: {desc}  ({len(cols)} đặc trưng đầu vào)')
        print('=' * 70)

        brow, bpred = lc.majority_baseline(Xtr, y_train, Xte, y_test, cv)
        rows.append({'Scenario': sc, **brow})
        preds[(sc, 'Majority class')] = bpred

        for name, clf in lc.make_models(include=model_names, skip_tabnet=skip_tabnet).items():
            NO_SEL = dict(use_corr=False, use_vif=False, use_kbest=False, use_embedded=False)
            sk = NO_SEL if sc == 'D' else None
            w_te = ds.weights.loc[Xte.index].values if ds.weights is not None else None
            row, yp, _, _ = lc.evaluate_model(name, clf, Xtr, y_train, Xte, y_test, cv, k_nb,
                                              boot_idx=boot_idx, sample_weight=w_te, sel_kwargs=sk)
            rows.append({'Scenario': sc, **row})
            preds[(sc, name)] = yp
            # Lưu ma trận nhầm lẫn vào reports/ablation
            save_confusion_matrix(y_test, yp, out_dir, sc, name)

    return pd.DataFrame(rows), preds, (y_test, boot_idx)


def wide_table(res, scenarios=('A', 'B', 'C')):
    wide = pd.DataFrame(index=pd.unique(res['Model']))
    for sc in scenarios:
        s = res[res.Scenario == sc].set_index('Model')
        wide[f'CV F1 {sc}'] = s['CV macro-F1']
    for sc in scenarios:
        s = res[res.Scenario == sc].set_index('Model')
        wide[f'Acc {sc}'] = s['Test accuracy']
    return wide.rename_axis('Model')


def h2_added_value(preds, y_test, boot_idx, model_names):
    """H2: macro-F1 của kịch bản A (lipid + non-lipid) trừ kịch bản D (chỉ lipid), CI bootstrap cặp."""
    rows = []
    for m in model_names:
        if ('A', m) in preds and ('D', m) in preds:
            d, lo, hi = lc.paired_bootstrap_diff(y_test, preds[('A', m)], preds[('D', m)], boot_idx)
            rows.append({'Model': m, 'macroF1(A) - macroF1(D)': d, 'CI95_lo': lo, 'CI95_hi': hi,
                         'CI chứa 0 (không đổi)?': bool(lo <= 0 <= hi)})
    return pd.DataFrame(rows)


def h1_vs_majority(res):
    """H1: macro-F1 kịch bản C so với đoán lớp đa số (kèm CI bootstrap của mô hình)."""
    c = res[res.Scenario == 'C'].set_index('Model')
    base = c.loc['Majority class', 'Test macro-F1']
    out = c.drop(index='Majority class')[['Test macro-F1', 'macro-F1 CI95_lo', 'macro-F1 CI95_hi',
                                          'Test accuracy', 'Acc CI95_lo', 'Acc CI95_hi']].copy()
    out['majority macro-F1'] = base
    out['majority accuracy'] = c.loc['Majority class', 'Test accuracy']
    out['macro-F1 CI cao hơn majority?'] = out['macro-F1 CI95_lo'] > base
    out['Acc CI cao hơn majority?'] = out['Acc CI95_lo'] > out['majority accuracy']
    return out.reset_index()


# ---------------------------------------------------------------------
# Phân tích độ nhạy
# ---------------------------------------------------------------------
def light_eval(pipe, Xtr, ytr, Xte, yte):
    pipe.fit(Xtr, ytr)
    yp = np.asarray(pipe.predict(Xte)).ravel()
    return {'Test accuracy': accuracy_score(yte, yp), 'Test macro-F1': lc.macro_f1(yte, yp),
            'Test balanced-acc': balanced_accuracy_score(yte, yp), 'Test QWK': lc.qwk(yte, yp)}


def sens_merge_classes(X_train_all, X_test_all, y_train, y_test, scenarios, models, k_nb):
    """Gộp High + Very high (4 lớp)."""
    y4_tr, y4_te = np.minimum(y_train, 3), np.minimum(y_test, 3)
    rows = []
    for sc in scenarios:
        cols = get_scenario_cols(X_train_all.columns, sc)
        for name, clf in models.items():
            r = light_eval(lc.build_pipeline(clone(clf), k_neighbors=k_nb), X_train_all[cols], y4_tr,
                           X_test_all[cols], y4_te)
            rows.append({'analysis': '4 lớp (High+Very high)', 'Scenario': sc, 'Model': name, **r})
            print(f'  [4-class {sc}] {name}: macro-F1 {r["Test macro-F1"]:.4f}')
    return pd.DataFrame(rows)


def sens_imbalance(X_train_all, X_test_all, y_train, y_test, scenarios, k_nb, names):
    """Không cân bằng vs SMOTE vs class_weight (class_weight chỉ áp dụng cho RF, CatBoost)."""
    rows = []
    for sc in scenarios:
        cols = get_scenario_cols(X_train_all.columns, sc)
        Xtr, Xte = X_train_all[cols], X_test_all[cols]
        for strategy in ['none', 'smote', 'class_weight']:
            cw = 'balanced' if strategy == 'class_weight' else None
            models = lc.make_models(class_weight=cw, include=names, skip_tabnet=True)
            for name, clf in models.items():
                if strategy == 'class_weight' and name not in ('Random Forest', 'CatBoost'):
                    continue
                imb = 'smote' if strategy == 'smote' else 'none'
                r = light_eval(lc.build_pipeline(clf, k_neighbors=k_nb, imbalance=imb), Xtr, y_train, Xte, y_test)
                rows.append({'analysis': 'imbalance', 'strategy': strategy, 'Scenario': sc, 'Model': name, **r})
                print(f'  [{strategy} | {sc}] {name}: macro-F1 {r["Test macro-F1"]:.4f}')
    return pd.DataFrame(rows)


def sens_regression_threshold(X_train_all, X_test_all, y_train, y_test, ldl_train, scenarios):
    """Hồi quy LDL liên tục rồi cắt ngưỡng ATP III so với phân loại trực tiếp."""
    rows = []
    regs = {'Ridge': Ridge(alpha=1.0), 'Random Forest Regressor': RandomForestRegressor(
        n_estimators=300, random_state=lc.RANDOM_STATE, n_jobs=1)}
    for sc in scenarios:
        cols = get_scenario_cols(X_train_all.columns, sc)
        sel = Pipeline(lc.selection_steps()).fit(X_train_all[cols], y_train)
        Ztr, Zte = sel.transform(X_train_all[cols]), sel.transform(X_test_all[cols])
        for name, reg in regs.items():
            reg = clone(reg).fit(Ztr, ldl_train)
            yp = lc.label_from_ldl(reg.predict(Zte))
            rows.append({'analysis': 'hồi quy rồi cắt ngưỡng', 'Scenario': sc, 'Model': name,
                         'Test accuracy': accuracy_score(y_test, yp), 'Test macro-F1': lc.macro_f1(y_test, yp),
                         'Test balanced-acc': balanced_accuracy_score(y_test, yp), 'Test QWK': lc.qwk(y_test, yp)})
            print(f'  [regression {sc}] {name}: macro-F1 {rows[-1]["Test macro-F1"]:.4f}')
    return pd.DataFrame(rows)


def sens_biopro(merged, biopro_cols, scenarios, names):
    """Thêm khối BIOPRO."""
    ds2 = lc.build_dataset(merged, biopro_cols, use_biopro=True)
    X_tr, X_te, y_tr, y_te = lc.split_data(ds2)
    k_nb = lc.smote_k(y_tr)
    rows = []
    for sc in scenarios:
        cols = get_scenario_cols(X_tr.columns, sc)
        for name, clf in lc.make_models(include=names, skip_tabnet=True).items():
            r = light_eval(lc.build_pipeline(clone(clf), k_neighbors=k_nb), X_tr[cols], y_tr, X_te[cols], y_te)
            rows.append({'analysis': '+BIOPRO', 'Scenario': sc, 'n_input_features': len(cols), 'Model': name, **r})
            print(f'  [+BIOPRO {sc}] {name} ({len(cols)} cột): macro-F1 {r["Test macro-F1"]:.4f}')
    return pd.DataFrame(rows)


def sens_preproc_ablation(X_train_all, X_test_all, y_train, y_test, scenarios, k_nb, names):
    """Bớt từng bước tiền xử lý/chọn lọc: corr, VIF, kbest, embedded."""
    variants = {'full (VERSION 4)': {}, 'no corr': {'use_corr': False}, 'no VIF': {'use_vif': False},
                'no kbest': {'use_kbest': False}, 'no embedded': {'use_embedded': False}}
    rows = []
    for sc in scenarios:
        cols = get_scenario_cols(X_train_all.columns, sc)
        for vname, kw in variants.items():
            for name, clf in lc.make_models(include=names, skip_tabnet=True).items():
                pipe = lc.build_pipeline(clone(clf), k_neighbors=k_nb, **kw)
                r = light_eval(pipe, X_train_all[cols], y_train, X_test_all[cols], y_test)
                n_sel = len(lc.trace_selection(pipe, cols)[0])
                rows.append({'analysis': 'preproc ablation', 'variant': vname, 'Scenario': sc,
                             'Model': name, 'n_selected': n_sel, **r})
                print(f'  [{vname} | {sc}] {name}: {n_sel} đặc trưng, macro-F1 {r["Test macro-F1"]:.4f}')
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', default=lc.DEFAULT_DATA_DIR)
    ap.add_argument('--out', default='reports/ablation')
    ap.add_argument('--scenarios', nargs='*', default=['A', 'B', 'C', 'D'])
    ap.add_argument('--models', nargs='*', default=None)
    ap.add_argument('--skip-tabnet', action='store_true')
    ap.add_argument('--n-boot', type=int, default=2000)
    ap.add_argument('--sensitivity', action='store_true')
    args, _ = ap.parse_known_args(argv)
    os.makedirs(args.out, exist_ok=True)

    merged, biopro_cols, _ = lc.load_merged(args.data_dir)
    ds = lc.build_dataset(merged, biopro_cols, use_biopro=False)
    split = lc.split_data(ds)
    X_train_all, X_test_all, y_train, y_test = split
    print(f'Train {len(y_train)} | Test {len(y_test)} | đặc trưng đầy đủ: {ds.X_all.shape[1]}')

    res, preds, (y_te, boot_idx) = run_scenarios(
        ds, split, args.scenarios, args.models, args.skip_tabnet, args.n_boot, args.out)
    res.to_csv(f'{args.out}/results_ablation_long.csv', index=False)
    print('\n=== TỔNG KẾT (dài) ===')
    print(res[['Scenario', 'Model', 'CV macro-F1', 'CV QWK', 'Test accuracy', 'Test macro-F1',
               'Test QWK', 'within_1_class']].round(4).to_string(index=False))

    abc = [s for s in ('A', 'B', 'C') if s in args.scenarios]
    wide = wide_table(res, abc)
    wide.round(4).to_csv(f'{args.out}/results_table_wide.csv')
    print('\n=== BẢNG RỘNG (như bảng báo cáo) ===')
    print(wide.round(4).to_string())

    names = [m for m in res['Model'].unique() if m != 'Majority class']
    if 'A' in args.scenarios and 'D' in args.scenarios:
        h2 = h2_added_value(preds, y_te, boot_idx, names)
        h2.to_csv(f'{args.out}/h2_added_value.csv', index=False)
        print('\n=== H2: giá trị bổ sung của biến non-invasive (A so với D) ===')
        print(h2.round(4).to_string(index=False))
    if 'C' in args.scenarios:
        h1 = h1_vs_majority(res)
        h1.to_csv(f'{args.out}/h1_vs_majority.csv', index=False)
        print('\n=== H1: kịch bản C so với đoán lớp đa số ===')
        print(h1.round(4).to_string(index=False))
        h1b_rows = []
        for m in names:
            for metric, fn in [('macro-F1', lc.macro_f1), ('accuracy', accuracy_score)]:
                d, lo, hi = lc.paired_bootstrap_diff(y_te, preds[('C', m)],
                                                     preds[('C', 'Majority class')], boot_idx, fn=fn)
                h1b_rows.append({'Model': m, 'metric': metric, 'C - majority': d,
                                 'CI95_lo': lo, 'CI95_hi': hi, 'hơn majority?': lo > 0})
        h1b = pd.DataFrame(h1b_rows)
        print('\n=== H1 (paired bootstrap): C trừ majority ===')
        print(h1b.round(4).to_string(index=False))
        h1b.to_csv(f'{args.out}/h1_paired_bootstrap.csv', index=False)

    if args.sensitivity:
        k_nb = lc.smote_k(y_train)
        fast = ['Random Forest', 'XGBoost']
        sens_sc = [s for s in ('A', 'C') if s in args.scenarios] or args.scenarios[:1]
        print('\n##### ĐỘ NHẠY #####')
        models_fast = lc.make_models(include=fast, skip_tabnet=True)
        parts = {
            'merge_classes': sens_merge_classes(X_train_all, X_test_all, y_train, y_test, sens_sc, models_fast, k_nb),
            'imbalance': sens_imbalance(X_train_all, X_test_all, y_train, y_test, sens_sc, k_nb, fast),
            'regression_threshold': sens_regression_threshold(
                X_train_all, X_test_all, y_train, y_test, ds.df_clean.loc[X_train_all.index, 'LBDLDL'], sens_sc),
            'biopro': sens_biopro(merged, biopro_cols, sens_sc, fast),
            'preproc_ablation': sens_preproc_ablation(X_train_all, X_test_all, y_train, y_test, sens_sc, k_nb,
                                                      ['Random Forest']),
        }
        for k, df in parts.items():
            df.to_csv(f'{args.out}/sensitivity_{k}.csv', index=False)
        print(f'\nĐã lưu sensitivity_*.csv vào {args.out}/')
    print(f'\nĐã lưu kết quả và ma trận nhầm lẫn vào {args.out}/')


if __name__ == '__main__':
    main()
