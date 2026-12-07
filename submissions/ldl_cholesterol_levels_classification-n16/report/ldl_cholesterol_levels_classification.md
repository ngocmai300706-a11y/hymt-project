# Phân loại mức LDL-Cholesterol từ các yếu tố xâm lấn và không xâm lấn (NHANES 2021–2023)

Nhóm n16 · MSSV 202414823, 202414851 · Lớp CTTT Kỹ thuật Y sinh 01 – K69

Mọi con số trong báo cáo lấy từ output của lần chạy cuối các script trong `src/` (seed 42); chạy lại theo hướng dẫn trong `README.md` sẽ ra cùng kết quả.

## 1. Bài toán

LDL-C là yếu tố nhân quả của bệnh tim mạch do xơ vữa (ASCVD). Mục tiêu: phân loại LDL-C của người trưởng thành vào 5 lớp theo NCEP ATP III (Optimal < 100, Near optimal 100–129, Borderline high 130–159, High 160–189, Very high ≥ 190 mg/dL), và đo xem mỗi nhóm biến đóng góp bao nhiêu:

- **Xâm lấn:** cholesterol toàn phần (TC), HDL-C, triglyceride (TG).
- **Không xâm lấn:** nhân khẩu học, nhân trắc, huyết áp/mạch, lối sống (hút thuốc, vận động, ngủ), kinh tế – xã hội.

Giả thuyết:
- **H1:** chỉ với biến không xâm lấn (kịch bản C), mô hình tốt hơn đoán lớp đa số.
- **H2:** thêm biến không xâm lấn vào lipid (A so với D) làm tăng macro-F1.

## 2. Dữ liệu

| Bước | Số dòng | Số cột |
|---|---|---|
| Ghép 10 file .XPT theo SEQN | 3.996 | 136 |
| Lọc: có LDL, tuổi ≥ 18, BMI 10–90 | 3.115 | 136 |
| Loại biến theo miền (định danh, trọng số, cờ, đơn vị SI, nhãn) | 3.115 | 64 |
| Giữ cột số, one-hot RIDRETH3, thêm `LBXTLG_log` | 3.115 | **65** |

Phân bố lớp: Optimal 1.344 (43,15%) · Near optimal 941 (30,21%) · Borderline high 566 (18,17%) · High 209 (6,71%) · Very high 55 (1,77%).

Mã NHANES "từ chối/không biết" (7/9, 777/999/7777/9999) được đổi thành NaN. Không có TG > 400 mg/dL trong mẫu (TG max 399).

## 3. Phương pháp

- **Chia tập trước mọi bước fit:** `train_test_split(test_size=0.2, stratify=y, random_state=42)` → train 2.492, test 623 (Very high: 11 mẫu test).
- **Pipeline (ImbPipeline, fit lại trong từng fold):** lọc thiếu ≥ 40% → StandardScaler → KNNImputer (k = 5) → VarianceThreshold → lọc tương quan |r| > 0,85 → VIF > 10 → SelectKBest ANOVA F (k = 15) → SelectFromModel RF (≥ 0,5 × mean) → SMOTE (k thích ứng theo lớp nhỏ nhất) → mô hình.
- **Mô hình:** Random Forest, XGBoost (baseline); CatBoost, MLP (64, 32), TabNet (đề xuất). Thêm 2 mốc so sánh: đoán lớp đa số và công thức Friedewald.
- **Đánh giá:** CV phân tầng 5-fold trên train; trên test: accuracy, macro-F1, balanced accuracy, QWK (vì nhãn có thứ tự), recall/F1 lớp Very high, khoảng tin cậy 95% bằng bootstrap phân tầng; so sánh cặp mô hình bằng McNemar + hiệu chỉnh Holm.
- **Kịch bản:** A = lipid + không xâm lấn (65 biến) · B = bỏ TG (63) · C = chỉ không xâm lấn (61) · D = chỉ lipid (4).

### Đặc trưng được chọn (kịch bản A, fit trên toàn tập train)

| Bước | Vào | Ra | Bỏ |
|---|---|---|---|
| Missing-ratio | 65 | 47 | 18 |
| VarianceThreshold | 47 | 46 | 1 |
| Correlation | 46 | 33 | 13 |
| VIF | 33 | 32 | 1 |
| SelectKBest (ANOVA F) | 32 | 15 | 17 |
| Embedded (RF) | 15 | **8** | 7 |

8 biến cuối: TC, TG, HDL, chiều cao, huyết áp tâm trương, mạch, chiều dài cánh tay, tỉ lệ thu nhập/ngưỡng nghèo. Qua 5 fold, TC, TG, HDL, huyết áp tâm trương, cánh tay và tỉ lệ thu nhập được chọn ở cả 5/5 fold.

## 4. Kết quả

### 4.1 Kịch bản A (tập test n = 623)

| Mô hình | CV macro-F1 | CV QWK | Test acc | Test macro-F1 | Balanced acc | Test QWK | Recall VH | F1 VH |
|---|---|---|---|---|---|---|---|---|
| Đoán lớp đa số | 0,1205 | 0,0000 | 0,4318 | 0,1206 | 0,2000 | 0,0000 | 0,0000 | 0,0000 |
| Công thức Friedewald | 0,9936 | 0,9961 | 0,9888 | 0,9902 | 0,9874 | 0,9946 | 1,0000 | 1,0000 |
| Random Forest | 0,7700 ± 0,0391 | 0,9208 | 0,8475 | 0,7870 | 0,7851 | 0,9244 | 0,7273 | 0,7273 |
| XGBoost | 0,8606 ± 0,0293 | 0,9577 | 0,9310 | 0,9051 | 0,9076 | 0,9669 | 0,9091 | 0,9091 |
| CatBoost | 0,8688 ± 0,0263 | 0,9622 | 0,9310 | 0,9022 | 0,9201 | 0,9670 | 1,0000 | 0,8800 |
| MLP | 0,8970 ± 0,0216 | **0,9745** | **0,9727** | **0,9570** | **0,9615** | **0,9869** | 0,9091 | 0,9091 |
| TabNet | **0,9084 ± 0,0189** | 0,9679 | 0,9454 | 0,9111 | 0,9428 | 0,9748 | 1,0000 | 0,8148 |

Khoảng tin cậy 95% của macro-F1 test: MLP 0,922–0,985; TabNet 0,873–0,950; XGBoost 0,864–0,940.

McNemar + Holm: MLP khác có ý nghĩa với mọi mô hình còn lại (p_Holm ≤ 0,024); XGBoost, CatBoost và TabNet không khác nhau có ý nghĩa.

![Ma trận nhầm lẫn kịch bản A](figures/confusion_matrices_scenarioA.png)

*Hình 1. Ma trận nhầm lẫn của 5 mô hình, kịch bản A, tập test.*

Với XGBoost, CatBoost, MLP và TabNet, mọi lỗi đều chỉ lệch 1 lớp. Random Forest có 1 ca Very high bị đoán thành Borderline high.

### 4.2 Ablation A/B/C/D

| Mô hình | CV F1 A | CV F1 B | CV F1 C | Acc A | Acc B | Acc C | Acc D |
|---|---|---|---|---|---|---|---|
| Đoán lớp đa số | 0,1205 | 0,1205 | 0,1205 | 0,4318 | 0,4318 | 0,4318 | 0,4318 |
| Random Forest | 0,7700 | 0,7523 | 0,2271 | 0,8475 | 0,8250 | 0,3900 | 0,9294 |
| XGBoost | 0,8606 | 0,7359 | 0,2173 | 0,9310 | 0,8283 | 0,3708 | 0,9470 |
| CatBoost | 0,8688 | 0,7591 | 0,2354 | 0,9310 | 0,8491 | 0,4141 | 0,9454 |
| MLP | 0,8970 | 0,7512 | 0,2219 | 0,9727 | 0,8427 | 0,3547 | 0,9823 |
| TabNet | 0,9084 | 0,7628 | 0,2156 | 0,9454 | 0,8379 | 0,2986 | 0,9663 |

- **H1 (C so với đoán lớp đa số, paired bootstrap):** macro-F1 cao hơn ở cả 5 mô hình (+0,09 đến +0,17, CI không chứa 0), nhưng accuracy không cao hơn (−0,13 đến −0,02). Biến không xâm lấn chỉ mang tín hiệu yếu.
- **H2 (A − D):** macro-F1 giảm từ −0,005 (MLP) đến −0,129 (RF); CI chứa 0 chỉ với MLP và CatBoost. **Không ủng hộ H2:** thêm biến không xâm lấn không giúp khi đã có lipid.

### 4.3 SHAP (lớp Very high, kịch bản A)

Thứ hạng trung bình qua 5 mô hình: TC 1,0 · TG 2,4 · HDL 3,4 · chiều cao 5,0 · thu nhập 5,4 · mạch 6,0 · cánh tay 6,2 · huyết áp tâm trương 6,6. TC đứng đầu ở cả 5 mô hình.

![SHAP beeswarm 5 mô hình](figures/shap_beeswarm_5models_A_veryhigh.png)

*Hình 2. SHAP beeswarm cho lớp Very high, kịch bản A.*

## 5. Kiểm tra rò rỉ dữ liệu

| Kiểm tra | Kết quả | Ý nghĩa |
|---|---|---|
| Công thức Friedewald so với nhãn NHANES | R² = 0,9999; sai lệch trung vị 0,2 mg/dL | Nhãn LDL-C của NHANES được tính từ TC, HDL, TG ⇒ kịch bản A/D thực chất là học lại công thức (rò rỉ nhãn theo cách tạo nhãn) |
| Pipeline đúng (C, RF) | macro-F1 0,234 | Mốc tham chiếu |
| Rò rỉ (a): chọn đặc trưng trên toàn bộ dữ liệu | 0,195 | Không làm tăng điểm ở dữ liệu này |
| Rò rỉ (b): SMOTE trước khi chia | 0,763 | Thổi phồng hơn 3 lần ⇒ lý do đặt SMOTE trong pipeline |
| Hoán vị nhãn 100 lần (C, RF) | quan sát 0,234; null 0,195 ± 0,016; p = 0,030 | Tín hiệu nhỏ nhưng trên mức ngẫu nhiên |
| Bộ test chống rò rỉ (cell `test_pipeline` trong notebook) | 7 PASS, 1 SKIP (chưa có data dictionary) | Ngưỡng nhãn, lọc cột theo kịch bản, chia tập trước khi fit, bước chọn đặc trưng không dùng cột nhãn |

## 6. Thảo luận và hạn chế

- TC và HDL quyết định phần lớn khả năng phân loại (accuracy B ≈ 0,83–0,85); thêm TG nâng lên 0,93–0,97. Nhưng vì nhãn được tính từ đúng 3 biến này, **kết quả cao ở kịch bản A/D không chứng minh được giá trị lâm sàng của mô hình**: công thức Friedewald miễn phí vẫn tốt hơn.
- Ý nghĩa thực tế nằm ở kịch bản C: không có xét nghiệm lipid thì không phân loại được LDL-C từ dữ liệu không xâm lấn trong NHANES.
- Hướng tiếp theo: dùng nhãn LDL đo trực tiếp (β-quantification hoặc direct assay) để TG trở thành đầu vào hợp lệ; dùng trọng số khảo sát NHANES khi suy rộng ra quần thể; kiểm định ngoài trên chu kỳ NHANES khác.
- Hạn chế: lớp Very high chỉ có 11 mẫu test nên recall/F1 lớp này dao động lớn; chỉ một lần chia train/test; SHAP cho MLP/TabNet dùng KernelExplainer trên 131 mẫu.
