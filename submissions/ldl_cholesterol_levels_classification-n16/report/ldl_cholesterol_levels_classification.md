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
| Loại biến theo miền (định danh, trọng số, cờ, đơn vị SI, nhãn; 72 cột) | 3.115 | 64 |
| Giữ cột số | 3.115 | 57 |
| One-hot RIDRETH3, bỏ RIDRETH1 | 3.115 | 61 |
| Thêm `LBXTLG_log` | 3.115 | **62** |

Phân bố lớp: Optimal 1.344 (43,15%) · Near optimal 941 (30,21%) · Borderline high 566 (18,17%) · High 209 (6,71%) · Very high 55 (1,77%).

Mã NHANES "từ chối/không biết" (7/9, 777/999/7777/9999) được đổi thành NaN. Không có TG > 400 mg/dL trong mẫu (TG max 399).

## 3. Phương pháp

- **Chia tập trước mọi bước fit:** `train_test_split(test_size=0.2, stratify=y, random_state=42)` → train 2.492, test 623 (Very high: 11 mẫu test).
- **Pipeline (ImbPipeline, fit lại trong từng fold):** lọc thiếu ≥ 40% → StandardScaler → KNNImputer (k = 5) → VarianceThreshold → lọc tương quan |r| > 0,85 → VIF > 10 → SelectKBest ANOVA F (k = 15) → SelectFromModel RF (≥ 0,5 × mean) → SMOTE (k thích ứng theo lớp nhỏ nhất) → mô hình.
- **Mô hình:** Random Forest, XGBoost (baseline); CatBoost, MLP (64, 32), TabNet (đề xuất). Thêm 2 mốc so sánh: đoán lớp đa số và công thức Friedewald.
- **Đánh giá:** CV phân tầng 5-fold trên train; trên test: accuracy, macro-F1, balanced accuracy, QWK (vì nhãn có thứ tự), recall/F1 lớp Very high, khoảng tin cậy 95% bằng bootstrap phân tầng; so sánh cặp mô hình bằng McNemar + hiệu chỉnh Holm.
- **Kịch bản:** A = lipid + không xâm lấn (62 biến) · B = bỏ TG (60) · C = chỉ không xâm lấn (58) · D = chỉ lipid (4: TC, HDL, TG, `LBXTLG_log`).

### Đặc trưng được chọn (kịch bản A, fit trên toàn tập train)

| Bước | Vào | Ra | Bỏ |
|---|---|---|---|
| Missing-ratio | 62 | 44 | 18 |
| VarianceThreshold | 44 | 43 | 1 |
| Correlation | 43 | 31 | 12 |
| VIF | 31 | 30 | 1 |
| SelectKBest (ANOVA F) | 30 | 15 | 15 |
| Embedded (RF) | 15 | **9** | 6 |

9 biến cuối: TC, HDL, TG, tuổi, chiều cao, huyết áp tâm trương, mạch, chiều dài cánh tay, tỉ lệ thu nhập/ngưỡng nghèo. Qua 5 fold, TC, TG, HDL, huyết áp tâm trương, cánh tay và tỉ lệ thu nhập được chọn ở cả 5/5 fold; vận động mạnh 4/5, thời gian ngủ và mạch 3/5.

## 4. Kết quả

### 4.1 Kịch bản A (tập test n = 623)

| Mô hình | CV macro-F1 | CV QWK | Test acc | Test macro-F1 | Balanced acc | Test QWK | Recall VH | F1 VH |
|---|---|---|---|---|---|---|---|---|
| Đoán lớp đa số | 0,1205 | 0,0000 | 0,4318 | 0,1206 | 0,2000 | 0,0000 | 0,0000 | 0,0000 |
| Công thức Friedewald | 0,9936 | 0,9961 | 0,9888 | 0,9902 | 0,9874 | 0,9946 | 1,0000 | 1,0000 |
| Random Forest | 0,7940 ± 0,0284 | 0,9289 | 0,8764 | 0,8389 | 0,8470 | 0,9367 | 0,8182 | 0,7826 |
| XGBoost | 0,8557 ± 0,0163 | 0,9559 | 0,9390 | 0,9262 | 0,9191 | 0,9704 | 0,9091 | 0,9524 |
| CatBoost | 0,8746 ± 0,0221 | 0,9623 | 0,9326 | 0,9154 | 0,9319 | 0,9680 | **1,0000** | 0,9167 |
| MLP | **0,9012 ± 0,0242** | **0,9765** | **0,9551** | **0,9533** | **0,9554** | **0,9784** | **1,0000** | **1,0000** |
| TabNet | 0,8978 ± 0,0229 | 0,9635 | 0,9518 | 0,9523 | 0,9455 | 0,9768 | **1,0000** | **1,0000** |

Khoảng tin cậy 95% của macro-F1 test: MLP 0,932–0,971; TabNet 0,932–0,969; XGBoost 0,891–0,954; CatBoost 0,881–0,949; Random Forest 0,786–0,886.

McNemar + Holm: Random Forest khác có ý nghĩa với cả 4 mô hình còn lại (p_Holm < 0,001); giữa XGBoost, CatBoost, MLP và TabNet không cặp nào khác nhau có ý nghĩa (gần nhất là CatBoost so với MLP: p = 0,009, p_Holm = 0,056).

![Ma trận nhầm lẫn kịch bản A](figures/confusion_matrices_scenarioA.png)

*Hình 1. Ma trận nhầm lẫn của 5 mô hình, kịch bản A, tập test.*

Với XGBoost, CatBoost, MLP và TabNet, mọi lỗi đều chỉ lệch 1 lớp (within-1-class = 1,000). Random Forest có 2 ca lệch từ 2 lớp trở lên (within-1-class = 0,997).

### 4.2 Ablation A/B/C

| Mô hình | CV F1 A | CV F1 B | CV F1 C | Acc A | Acc B | Acc C | AUC A | AUC B | AUC C | Spe A | Spe B | Spe C |
|---|---|---|---|---|---|---|---|
| Đoán lớp đa số | 0,1205 | 0,1205 | 0,1205 | 0,4318 | 0,4318 | 0,4318 | 0,4318 | --- | --- | --- | --- | --- | --- |
| Random Forest | 0,7940 | 0,7465 | 0,2265 | 0,8764 | 0,8283 | 0,3820 | 0,7319 | --- | --- | --- | --- | --- | --- |
| XGBoost | 0,8557 | 0,7417 | 0,2198 | 0,9390 | 0,8427 | 0,3836 | 0,7287 | --- | --- | --- | --- | --- | --- |
| CatBoost | 0,8746 | 0,7572 | 0,2268 | 0,9326 | 0,8427 | 0,4173 | 0,7737 | --- | --- | --- | --- | --- | --- |
| MLP | 0,9012 | 0,7472 | 0,2271 | 0,9551 | 0,8491 | 0,3531 | 0,7673 | --- | --- | --- | --- | --- | --- |
| TabNet | 0,8978 | 0,7633 | 0,1982 | 0,9518 | 0,8395 | 0,2520 | 0,7913 | --- | --- | --- | --- | --- | --- |

- **H1 (C so với đoán lớp đa số, bootstrap):** macro-F1 test 0,19–0,29 so với 0,12, CI 95% của cả 5 mô hình nằm hoàn toàn trên mức đoán lớp đa số; nhưng accuracy không cao hơn (0,25–0,42 so với 0,43; CI không vượt mức đa số ở mô hình nào). Biến không xâm lấn chỉ mang tín hiệu yếu.
- **H2 (A − D, paired bootstrap):** macro-F1 tăng từ +0,146 (RF) đến +0,228 (XGBoost); CI 95% không chứa 0 ở cả 5 mô hình. **Về số liệu, H2 được ủng hộ.** Tuy vậy, kết quả này cần đọc thận trọng (xem mục 6): kịch bản D chỉ còn 0,73–0,79 accuracy, thấp hơn cả kịch bản B vốn không có TG, trong khi nhãn là hàm xác định của chính 3 biến lipid.

### 4.3 SHAP (lớp Very high, kịch bản A)

Thứ hạng trung bình qua 5 mô hình: TC 1,0 · TG 2,4 · HDL 3,0 · huyết áp tâm trương 6,0 · chiều cao 6,0 · thu nhập 6,0 · cánh tay 6,2 · mạch 6,6 · tuổi 7,8. TC đứng đầu ở cả 5 mô hình; 3 biến lipid chiếm 3 hạng đầu ở cả 5 mô hình.

![SHAP beeswarm 5 mô hình](figures/shap_beeswarm_5models_A_veryhigh.png)

*Hình 2. SHAP beeswarm cho lớp Very high, kịch bản A.*

## 5. Kiểm tra rò rỉ dữ liệu

| Kiểm tra | Kết quả | Ý nghĩa |
|---|---|---|
| Công thức Friedewald so với nhãn NHANES | R² = 0,9999; sai lệch trung vị 0,2 mg/dL (p95: 0,4) | Nhãn LDL-C của NHANES được tính từ TC, HDL, TG ⇒ kịch bản A/D thực chất là học lại công thức (rò rỉ nhãn theo cách tạo nhãn) |
| Pipeline đúng (C, RF) | macro-F1 0,237 | Mốc tham chiếu |
| Rò rỉ (a): chọn đặc trưng trên toàn bộ dữ liệu | 0,203 | Không làm tăng điểm ở dữ liệu này |
| Rò rỉ (b): SMOTE trước khi chia | 0,775 | Thổi phồng hơn 3 lần ⇒ lý do đặt SMOTE trong pipeline |
| Hoán vị nhãn 100 lần (C, RF) | quan sát 0,237; null 0,197 ± 0,013; p = 0,020 | Tín hiệu nhỏ nhưng trên mức ngẫu nhiên |
| Bộ test chống rò rỉ (cell `test_pipeline` trong notebook) | 7 PASS, 1 SKIP (chưa có data dictionary) | Ngưỡng nhãn, lọc cột theo kịch bản, chia tập trước khi fit, bước chọn đặc trưng không dùng cột nhãn |

## 6. Thảo luận và hạn chế

- TC và HDL quyết định phần lớn khả năng phân loại (accuracy B ≈ 0,83–0,85); thêm TG (kịch bản A) nâng lên 0,88–0,96. Nhưng vì nhãn được tính từ đúng 3 biến này, **kết quả cao ở kịch bản A không chứng minh được giá trị lâm sàng của mô hình**: công thức Friedewald miễn phí vẫn tốt hơn mọi mô hình (macro-F1 0,990 so với tối đa 0,953).
- Kịch bản D (chỉ lipid) kém hơn A và cả B là điều bất thường: về lý thuyết 3 biến lipid đủ để tái tạo nhãn. Nhiều khả năng nguyên nhân nằm ở pipeline chọn đặc trưng khi chỉ có 4 đầu vào (lọc tương quan/VIF loại một trong hai biến TG và `LBXTLG_log`, bước SelectFromModel ≥ 0,5 × mean có thể bỏ thêm một biến lipid), chứ không hẳn do biến không xâm lấn mang thông tin thật. Vì vậy mức chênh A − D ở H2 có thể phản ánh việc D bị mất biến lipid hơn là đóng góp của biến không xâm lấn; nên kiểm tra lại số biến thực sự được giữ ở D hoặc chạy D không qua bước chọn đặc trưng.
- Ý nghĩa thực tế nằm ở kịch bản C: không có xét nghiệm lipid thì không phân loại được LDL-C từ dữ liệu không xâm lấn trong NHANES (accuracy không vượt đoán lớp đa số).
- Hướng tiếp theo: dùng nhãn LDL đo trực tiếp (β-quantification hoặc direct assay) để TG trở thành đầu vào hợp lệ; dùng trọng số khảo sát NHANES khi suy rộng ra quần thể; kiểm định ngoài trên chu kỳ NHANES khác.
- Hạn chế: lớp Very high chỉ có 11 mẫu test nên recall/F1 lớp này dao động lớn (MLP và TabNet đạt 1,000 nhưng chỉ dựa trên 11 ca); chỉ một lần chia train/test; SHAP cho MLP/TabNet dùng KernelExplainer trên 131 mẫu.
