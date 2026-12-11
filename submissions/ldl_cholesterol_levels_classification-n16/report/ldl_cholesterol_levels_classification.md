# Phân loại mức LDL-Cholesterol từ các yếu tố xâm lấn và không xâm lấn (NHANES 2021–2023)

Nhóm n16 · MSSV 202414823, 202414851 · Lớp CTTT Kỹ thuật Y sinh 01 – K69

Mọi con số trong báo cáo lấy từ output của lần chạy cuối các script trong `src/` (seed 42); chạy lại theo hướng dẫn trong `README.md` sẽ ra cùng kết quả.

## 1. Bài toán

LDL-C là yếu tố nhân quả của bệnh tim mạch do xơ vữa (ASCVD). Mục tiêu: phân loại LDL-C của người trưởng thành vào 5 lớp theo NCEP ATP III (Optimal < 100, Near optimal 100–129, Borderline high 130–159, High 160–189, Very high ≥ 190 mg/dL), và đo xem mỗi nhóm biến đóng góp bao nhiêu:

- **Xâm lấn:** cholesterol toàn phần (TC), HDL-C, triglyceride (TG).
- **Không xâm lấn:** nhân khẩu học, nhân trắc, huyết áp/mạch, lối sống (hút thuốc, vận động, ngủ), kinh tế – xã hội.

Giả thuyết:
### Giả thuyết nghiên cứu và Phân tích kiểm định

Để đánh giá định lượng giá trị đóng góp của từng nhóm đặc trưng đầu vào đối với bài toán phân tầng 5 mức nguy cơ LDL-C, nghiên cứu thiết lập các giả thuyết kiểm định thống kê trên tập kiểm tra độc lập (sử dụng phương pháp *stratified* và *paired bootstrap* với $B = 2000$):

* **Giả thuyết H1 (Vai trò hoàn thiện phân tầng nguy cơ của Triglycerides — Kịch bản A so với B):** Khi mô hình đã có thông tin lâm sàng không xâm lấn cùng TC và HDL, việc bổ sung chỉ số Triglycerides (TG) giúp hoàn thiện thông tin chuyển hóa lipid, từ đó cải thiện rõ rệt khả năng phân tách ranh giới giữa các mức nguy cơ LDL-C (thể hiện qua sự gia tăng có ý nghĩa thống kê của *macro-F1* và giảm tỷ lệ phân loại nhầm giữa các nhóm kề nhau).
* **Giả thuyết H2 (Tính tất yếu của xét nghiệm sinh hóa so với sàng lọc không xâm lấn — Kịch bản A so với C):** Các đặc trưng nhân trắc học và thông tin lâm sàng không xâm lấn đơn thuần không đủ sức phân tầng chính xác 5 mức nguy cơ LDL-C; việc bổ sung bộ ba chỉ số xét nghiệm lipid (TC, HDL, TG) tạo ra bước nhảy vọt có ý nghĩa thống kê về năng lực nhận diện đồng đều trên tất cả các nhóm nguy cơ (đặc biệt là giảm bỏ sót các nhóm nguy cơ cao và rất cao).
---

### Ma trận bằng chứng
| # | Bài báo (tác giả, năm) | DOI / liên kết | Tập dữ liệu (n, nguồn) | Phương pháp | Kết quả chính (chỉ số, giá trị) | Kiểm định ngoài (có / không) | Hạn chế chính |
|---|---|---|---|---|---|---|---|
| 1 | Fazakis et al. (2021) | DOI:10.5220/0010727200003063 | ELSA (n=7,526) | 8 mô hình học máy, kiểm định chéo 10 phần, undersampling, 22 đặc trưng (Gini & Stepwise) | Độ chính xác (Accuracy): 56.0%–63.0% | Không | Quá trình undersampling và giảm đặc trưng được thực hiện trước khi kiểm định chéo (rủi ro rò rỉ dữ liệu). Khả năng dự báo thấp khi chỉ dùng các đặc trưng không xâm lấn |
| 2 | García-D'Urso et al. (2022) | DOI:10.1109/ACCESS.2022.3178419 | Người trưởng thành thừa cân (n=84) | ETR, RFE, tối ưu hóa siêu tham số, RFR | Các chỉ số MAE / RMSE | Không | Cỡ mẫu rất nhỏ, tiềm ẩn nguy cơ rò rỉ dữ liệu theo đối tượng |
| 3 | Kwon et al. (2022) | DOI:10.3389/fcvm.2022.824574 | Khám sức khỏe (n=129,930 GSHC + n=46,470 KOICA) | Mạng nơ-ron sâu hình kim tự tháp (Pyramid DNN) với 6 tầng ẩn (30 node/tầng), kiểm định chéo 10 phần | Độ chính xác vượt trội so với công thức Friedewald và NIH | Có (KOICA) | Sử dụng tham chiếu xét nghiệm đồng nhất, không phải chuẩn vàng định lượng $\beta$ ($\beta$-quantification) |
| 4 | Li et al. (2022) | DOI:10.1186/s12944-022-01721-y | NHANES 2007–2018 (n=15,499) | Hồi quy logistic đa biến & phân tích tăng triglyceride máu qua các phân nhóm nhân khẩu học | Tỷ số chênh hiệu chỉnh (Adjusted Odds Ratios) | Không | Nghiên cứu dịch tễ học mô tả; không xây dựng mô hình dự báo học máy |
| 5 | Fan et al. (2022) | DOI:10.1016/j.cca.2022.08.007 | Hồ sơ người Trung Quốc (n=111,448) | Random Forest, Cây quyết định; huấn luyện trên kiểm định chéo 5 phần, kiểm định ngoài trên 3 tập dữ liệu riêng biệt; so sánh với Friedewald, Martin/Hopkins và Sampson | Tỷ số lỗi thấp hơn ở quần thể Trung Quốc; ít bị ảnh hưởng bởi tuổi; ước lượng LDL-C độ chính xác cao | Có (3 tập ngoài) | Thiếu chuẩn vàng định lượng $\beta$; sử dụng các tỷ số lipid đại số trực tiếp. Chỉ dùng tuổi, giới tính và các tham số lipid, với các đặc trưng dẫn xuất như TC–HDL và TC–TG vốn cộng tuyến theo thiết kế; không báo cáo lọc VIF hoặc tương quan, và không xem xét các biến lâm sàng/nhân trắc. |
| 6 | Kim et al. (2024) | DOI:10.1093/labmed/lmad114 | KNHANES (n=9,402) | Hồi quy, hồi quy phạt, Random Forest, XGBoost, và mô hình học máy 2 bước đề xuất (Linear + XGB/RF), so sánh với các công thức Friedewald, Martin và Sampson | Độ phù hợp (Concordance): 85.1%, RMSE thấp nhất | Có (Các năm độc lập) | Vẫn phụ thuộc vào các đo lường xét nghiệm sinh hóa máu xâm lấn; không thể nắm bắt trọn vẹn mối quan hệ lipid phi tuyến tính |
| 7 | Han et al. (2025) | DOI:10.1038/s41598-025-88693-y | Trung tâm Y tế Asan EMR, Seoul | XGBoost, RF, Hồi quy logistic; đánh giá các chỉ số hiệu năng | AUROC trung bình khoảng ~0.695 (ngay cả sau khi giảm số lượng đặc trưng hơn 43%) | Không | Mất 48% cỡ mẫu do thiếu dữ liệu LDL theo dõi (sai lệch chọn mẫu) |
| 8 | Mansoori et al. (2025) | DOI:10.1007/s44200-025-00089-5 | Đoàn hệ MASHAD (n=7,526) | Hồi quy logistic, Cây quyết định, và Bootstrap Forest | Xác định các yếu tố dự báo chính: PAL, giới tính, vòng hông, vòng cánh tay, và sải tay ngắn | Không | Thiếu dữ liệu xu hướng HDL-C dọc cho vùng Mashad; kết quả không thể ngoại suy sang các vùng có thói quen lối sống khác |
| 9 | Meng et al. (2025) | DOI:10.7717/peerj.19248 | Hồ sơ lâm sàng từ Bệnh viện Đại học Diên Biên (n=120,174) | Hồi quy tuyến tính, KNN, Cây quyết định, Random Forest, XGBoost, MLP regressor, so sánh với Friedewald, Sampson và các công thức khác | Các mô hình học máy vượt trội hơn công thức truyền thống; Random Forest và XGBoost đạt độ chính xác cao nhất ($R^2 = 0.94$, MSE = 89.25) | Không | Việc điền khuyết, xử lý ngoại lai và xếp hạng tầm quan trọng được thực hiện trước khi chia tập dữ liệu. Đầu vào là TC, HDL-C và TG được đo lường, do đó mô hình chủ yếu học lại công thức Friedewald; không báo cáo kiểm tra đa cộng tuyến và độ chính xác giảm khi TG > 300 mg/dL |
| 10 | Orhan et al. (2026) | DOI:10.3390/diagnostics16132031 | Tập dữ liệu lâm sàng LIS (n=11,681) | Hồi quy tuyến tính, Random Forest, SVR, XGBoost (kiểm định chéo 10 phần) | XGBoost đạt sai số thấp nhất và độ ổn định cao nhất (MAE: 14.7 mg/dL, RMSE: 20.22 mg/dL, $r = 0.780$); độ chính xác phân loại lâm sàng cao hơn (lên tới 66%) | Không | Độ chính xác phân loại lâm sàng trung bình (khoảng 1/3 bị phân loại sai); độ chính xác hạn chế ở bệnh nhân tăng triglyceride máu nặng |
| 11 | Ahmed et al. (2026) | DOI: 10.1016/j.clinsp.2026.101068 | Hồ sơ lipid Dubai Health (n=96,492) | RF, XGBoost, Mạng nơ-ron, k-NN và Bayesian Ridge; sử dụng tổng cholesterol, HDL-C và triglycerides làm biến đầu vào | Tất cả các mô hình đạt $R^2$ từ 0.996 đến 1.000 ở nữ và 0.996 đến 0.999 ở nam; sai số dự báo tối thiểu ($\text{MAE} \le 0.96$ mg/dL) | Không | Đánh giá trên đoàn hệ phòng xét nghiệm lớn; tích hợp giải thích SHAP nhưng phụ thuộc trực tiếp vào các đặc trưng bảng lipid chuẩn |
| 12 | Al Dhuhli et al. (2026) | DOI: 10.1016/j.plabm.2026.e00524 | Huyết thanh lâm sàng (n=303) | ANN, Hồi quy tuyến tính, Hồi quy Ridge, so sánh với 10 công thức truyền thống | ANN, Hồi quy tuyến tính và Ridge đạt hệ số tương quan cao nhất ($R = 0.97$); ANN cho độ lệch trung bình thấp nhất (0.04 mM); các công thức Puavilai và DeLong cũng cho tương quan mạnh ($r \approx 0.97$) | Không | Dựa trên tập dữ liệu phòng xét nghiệm mà thiếu các đoàn hệ kiểm định ngoài rộng lớn hơn |
| 13 | Sezer et al. (2024) | DOI: 10.1016/j.clinbiochem.2024.110791 | LIS của AECH ($n = 55.756, 60.217$) | Gradient Boosting, Random Forests, SVM, Cây quyết định + XAI (SHAP + LIME) | $r = 0.98$ | Không | Lỗi ranh giới (Boundary Error) khi dự đoán giá trị LDL-C liên tục thông qua hồi quy và ánh xạ thủ công chúng sang các phân mức ATP III |

### Khoảng trống 

| Mã | Khoảng trống nghiên cứu | Bằng chứng | Hướng giải quyết của nhóm |
|---|---|---|---|
| G1 | **Các mô hình hiện tại chỉ dựa vào xét nghiệm máu lipid đã bỏ sót nhiều biến số lâm sàng và nhân khẩu học quan trọng, tạo ra khoảng trống về tính cá nhân hóa của mô hình, độ ổn định theo phân nhóm và khả năng tổng quát hóa trên nhiều quần thể.** | #9, #10, #11 | Bổ sung các yếu tố quyết định không xâm lấn (*non-invasive determinants*) và đánh giá vai trò của chúng trong việc ước tính các phân mức LDL-C. |
| G2 | **Gặp lỗi ranh giới (*Boundary Error*) khi dự đoán giá trị LDL-C liên tục bằng hồi quy rồi ánh xạ thủ công sang các phân tầng ATP III.** | #13 | Phân loại trực tiếp các mức độ LDL-C theo phân tầng ATP III. |
| G3 | **Việc điền khuyết, xử lý ngoại lai và xếp hạng mức độ quan trọng được thực hiện trước khi chia tập dữ liệu; thiếu báo cáo lọc VIF hoặc tương quan; việc giảm mẫu (*undersampling*) và giảm chiều theo mức độ quan trọng được áp dụng trước khi kiểm định chéo (nguy cơ rò rỉ dữ liệu).** | #1, #2, #5, #8, #9, #12 | Chia tập phân tầng (*stratified split*) trước; mọi bước tiền xử lý (lọc khuyết, chuẩn hóa, điền khuyết KNN, bộ lọc, chọn đặc trưng, SMOTE) đều nằm trong một `ImbPipeline` và được huấn luyện lại trên từng fold. Áp dụng `CorrelationFilter` và `VIFFilter` bên trong từng fold. |
| G4 | **Chỉ đánh giá trên các mô hình học máy cơ bản; các mô hình học sâu chưa được kiểm thử khi dữ liệu chứa các đặc trưng phi tuyến tính (các yếu tố không xâm lấn).** | #1 -> #12 | Huấn luyện và kiểm thử trên mô hình học máy LightGBM cùng các mô hình học sâu TabNet và MLP. |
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
- **Kịch bản:** A = lipid + không xâm lấn (62 biến) · B = bỏ TG (60) · C = chỉ không xâm lấn (58).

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

![Đặc trưng mô hình dùng - kịch bản A](figures/selection_feature_A.png)

*Hình 1. Độ quan trọng của các biến đặc trưng được chọn lọc cuối cùng, Kịch bản A.*

### Đặc trưng được chọn (kịch bản B, fit trên toàn tập train)

| Bước | Vào | Ra | Bỏ |
|---|---|---|---|
| Missing-ratio | 60 | 42 | 18 |
| VarianceThreshold | 42 | 41 | 1 |
| Correlation | 41 | 30 | 11 |
| VIF | 30 | 29 | 1 |
| SelectKBest (ANOVA F) | 29 | 15 | 14 |
| Embedded (RF) | 15 | **9** | 6 |

**9 biến cuối:** TC (`LBXTC`), HDL (`LBDHDD`), tuổi (`RIDAGEYR`), chiều cao (`BMXHT`), huyết áp tâm trương (`BPXODI1`), mạch (`BPXOPLS1`), chiều dài cánh tay (`BMXARML`), tỉ lệ thu nhập/ngưỡng nghèo (`INDFMPIR`), và tần suất vận động mạnh (`PAD790Q`). Trong đó, **Cholesterol toàn phần (`LBXTC`)** đóng góp mức độ quan trọng vượt trội (`RF importance = 0,4685`, `F-score = 1940,72`, $p < 0,0001$), theo sau là **HDL (`LBDHDD`)** (`RF importance = 0,0744`, $p = 0,0042$) và nhóm chỉ số nhân trắc – huyết áp.

![Đặc trưng mô hình dùng - kịch bản B](figures/selection_feature_B.png)

*Hình 2. Độ quan trọng của các biến đặc trưng được chọn lọc cuối cùng, Kịch bản B.*

### Đặc trưng được chọn (kịch bản C, fit trên toàn tập train)

| Bước | Vào | Ra | Bỏ |
|---|---|---|---|
| Missing-ratio | 58 | 40 | 18 |
| VarianceThreshold | 40 | 39 | 1 |
| Correlation | 39 | 28 | 11 |
| VIF | 28 | 27 | 1 |
| SelectKBest (ANOVA F) | 27 | 15 | 12 |
| Embedded (RF) | 15 | **10** | 5 |

**10 biến cuối:** chiều cao (`BMXHT`), tuổi (`RIDAGEYR`), huyết áp tâm trương (`BPXODI1`), chiều dài đùi trên (`BMXLEG`), chiều dài cánh tay (`BMXARML`), mạch (`BPXOPLS1`), tỉ lệ thu nhập/ngưỡng nghèo (`INDFMPIR`), thời lượng ngủ ngày thường (`SLD012`), tần suất vận động mạnh (`PAD790Q`), và trình độ học vấn (`DMDEDUC2`). Khi loại bỏ hoàn toàn các chỉ số lipid máu, mức độ đóng góp được phân bổ đồng đều hơn giữa nhóm chỉ số nhân trắc – huyết áp (`BMXHT`: `0,1106`; `RIDAGEYR`: `0,1104`; `BPXODI1`: `0,1065`, $p < 0,0001$) và các yếu tố lối sống – kinh tế xã hội (`INDFMPIR`: `0,0939`, $p = 0,0010$; `SLD012`: `0,0756`; `PAD790Q`: `0,0666`).

![Đặc trưng mô hình dùng - kịch bản C](figures/selection_feature_C.png)

*Hình 3. Độ quan trọng của các biến đặc trưng được chọn lọc cuối cùng, Kịch bản C.*

## 4. Kết quả

### 4.1 Kịch bản A (tập test n = 623)

| Mô hình | CV macro-F1 | CV QWK | Test acc | Test macro-F1 | Balanced acc | Test QWK | Recall VH | F1 VH | AUC OvR | Brier |
|---|---|---|---|---|---|---|---|---|---|---|
| Logistic Regression | **0,9695 ± 0,0129** | **0,9918** | **0,9791** | 0,9508 | **0,9568** | **0,9900** | **0,9091** | 0,8696 | **0,9996** | **0,0329** |
| Random Forest | 0,8406 ± 0,0267 | 0,9499 | 0,8973 | 0,8864 | 0,8871 | 0,9507 | **0,9091** | 0,9091 | 0,9926 | 0,1286 |
| XGBoost | 0,8556 ± 0,0080 | 0,9553 | 0,9213 | 0,9163 | 0,9083 | 0,9618 | **0,9091** | **0,9524** | 0,9941 | 0,1142 |
| CatBoost | 0,8661 ± 0,0283 | 0,9634 | 0,9326 | 0,9022 | 0,9085 | 0,9677 | **0,9091** | 0,8696 | 0,9960 | 0,0913 |
| MLP | 0,9157 ± 0,0308 | 0,9773 | 0,9695 | **0,9602** | 0,9523 | 0,9852 | **0,9091** | **0,9524** | 0,9990 | 0,0448 |
| TabNet | 0,9205 ± 0,0276 | 0,9709 | 0,9502 | 0,9157 | 0,9292 | 0,9765 | **0,9091** | 0,8333 | 0,9977 | 0,0844 |

**Khoảng tin cậy 95% (Bootstrap 2.000 lần lặp):**
* **Test macro-F1:** MLP `0,9268–0,9825`; Logistic Regression `0,9122–0,9846`; XGBoost `0,8806–0,9437`; TabNet `0,8730–0,9557`; CatBoost `0,8611–0,9414`; Random Forest `0,8458–0,9220`.
* **Test QWK:** Logistic Regression `0,9845–0,9954`; MLP `0,9784–0,9915`; TabNet `0,9686–0,9845`; CatBoost `0,9587–0,9765`; XGBoost `0,9517–0,9718`; Random Forest `0,9398–0,9622`.
* **AUC OvR:** Logistic Regression `0,9992–0,9999`; MLP `0,9982–0,9996`; TabNet `0,9964–0,9987`; CatBoost `0,9941–0,9976`; XGBoost `0,9916–0,9963`; Random Forest `0,9899–0,9952`.
* **Brier score:** Logistic Regression `0,0241–0,0418`; MLP `0,0286–0,0620`; TabNet `0,0684–0,1004`; CatBoost `0,0720–0,1125`; XGBoost `0,0868–0,1429`; Random Forest `0,1066–0,1494`.

![Calibration chung - Kịch bản A](figures/calib_A.png)

*Hình 4. Đường cong hiệu chuẩn của 6 mô hình Kịch bản A.*

### Kết quả đánh giá hiệu chuẩn (Calibration) tổng quát (95% CI bootstrap, $B = 2,000$)

| Mô hình | ECE | Intercept | Intercept 95% CI | Slope | Slope 95% CI | Brier đa lớp | Brier 95% CI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 0,0226 | 0,9673 | [0,485, 1,688] | 3,7392 | [2,329, 8,379] | **0,0329** | [0,0241, 0,0418] |
| MLP | **0,0113** | -0,2763 | [-0,845, 0,406] | **0,8434** | [0,623, 1,299] | 0,0448 | [0,0286, 0,0620] |
| TabNet | 0,0441 | 0,8248 | [0,495, 1,267] | 1,7115 | [1,287, 2,444] | 0,0844 | [0,0684, 0,1004] |
| CatBoost | 0,0162 | **0,0829** | [-0,223, 0,447] | 1,3142 | [1,043, 1,732] | 0,0913 | [0,0720, 0,1125] |
| XGBoost | 0,0348 | -0,8577 | [-1,248, -0,423] | 0,7390 | [0,605, 0,922] | 0,1142 | [0,0868, 0,1429] |
| Random Forest | 0,0432 | 0,1769 | [-0,062, 0,467] | 1,8504 | [1,412, 2,555] | 0,1286 | [0,1066, 0,1494] |

**Kiểm định cặp mô hình (McNemar + Holm–Bonferroni):**
* **Logistic Regression** vượt trội có ý nghĩa thống kê so với 4 mô hình Random Forest, XGBoost, CatBoost ($p_{\text{Holm}} < 0,0001$) và TabNet ($p_{\text{Holm}} = 0,0205$), đồng thời tương đương về mặt thống kê với **MLP** ($p = 0,1796$, $p_{\text{Holm}} = 0,4055$).
* **MLP** đạt `Test macro-F1` cao nhất (`0,9602`) và khác biệt có ý nghĩa thống kê so với các mô hình cây quyết định gồm Random Forest ($p_{\text{Holm}} < 0,0001$), XGBoost ($p_{\text{Holm}} < 0,0001$) và CatBoost ($p_{\text{Holm}} = 0,0001$), nhưng không khác biệt có ý nghĩa với TabNet ($p_{\text{Holm}} = 0,2004$).
* **Random Forest** thấp hơn có ý nghĩa thống kê so với hầu hết các mô hình còn lại (CatBoost $p_{\text{Holm}} = 0,0075$; TabNet $p_{\text{Holm}} = 0,0001$; MLP và Logistic Regression $p_{\text{Holm}} < 0,0001$), ngoại trừ XGBoost ($p_{\text{Holm}} = 0,1185$).

**Phân tích**
* **Hiệu năng phân loại vượt trội:** **MLP** (`Test macro-F1 = 0,9602`, `AUC OvR = 0,9990`) và **Logistic Regression** (`Test accuracy = 0,9791`, `Test QWK = 0,9900`, `AUC OvR = 0,9996`) đạt kết quả cao nhất và tương đương nhau về mặt thống kê ($p_{\text{Holm}} = 0,4055$), vượt trội có ý nghĩa so với các mô hình cây quyết định (Random Forest, XGBoost, CatBoost với $p_{\text{Holm}} \le 0,0001$). Kết quả này phản ánh đặc trưng tuyến tính và trơn của ranh giới phân tầng LDL-C theo ngưỡng NCEP ATP III.
* **Khả năng nhận diện nhóm nguy cơ rất cao ($\text{LDL-C} \ge 190\text{ mg/dL}$):** Nhờ tích hợp SMOTE bên trong từng fold CV, cả 6 mô hình đều duy trì độ nhạy cao và ổn định (`Recall VH = 0,9091`), trong đó **MLP** và **XGBoost** đạt độ cân bằng tốt nhất ở nhóm thiểu số này (`F1 VH = 0,9524`).
* **Độ tin cậy xác suất dự báo (Calibration):** **MLP** (`ECE = 0,0113`, `Slope = 0,8434 [0,623; 1,299]`) và **CatBoost** (`ECE = 0,0162`, `Slope = 1,3142 [1,043; 1,732]`) cho độ hiệu chuẩn xác suất tốt nhất với khoảng tin cậy 95% của hệ số góc đều bao chứa giá trị lý tưởng $1,0$, đảm bảo xác suất đầu ra phản ánh sát xác suất thực tế trên lâm sàng.
* **Giá trị tham chiếu:** Kịch bản A thiết lập **mốc hiệu năng chuẩn** khi có đầy đủ xét nghiệm lipid nền, làm cơ sở đối chiếu định lượng trực tiếp cho các kịch bản sàng lọc tiết kiệm chi phí và không xâm lấn (Kịch bản B và C).

![Ma trận nhầm lẫn kịch bản A](figures/cfm_A.png)

*Hình 5. Ma trận nhầm lẫn của 6 mô hình Kịch bản A.*

**Nhận xét ma trận nhầm lẫn:**

* **Tập trung cao trên đường chéo chính:** Cả 6 mô hình đều phân loại chính xác phần lớn mẫu ở mọi phân tầng nguy cơ, trong đó **Logistic Regression** và **MLP** ít điểm dự đoán lệch ngoài đường chéo.
* **Không xảy ra nhầm lẫn nghiêm trọng (lệch quá 1 bậc):** Toàn bộ các ca dự đoán sai chỉ rơi vào **các lớp liền kề trực tiếp** , đạt `within_1_class = 1,0000` (100% dự đoán nằm trong phạm vi $\pm 1$ bậc nguy cơ) và không có trường hợp nào bỏ sót từ nhóm nguy cơ cao sang nhóm bình thường.
* **Độ nhạy cao ở nhóm nguy cơ rất cao (*Very high*):** Tất cả 6 mô hình đều nhận diện chính xác **10/11 ca** thuộc nhóm *Very high* (`Recall = 90,91%`), ca duy nhất bị lệch chỉ rơi sang lớp kề cận là *High* nên vẫn giữ được cảnh báo nguy cơ ở mức cao trên lâm sàng.

### 4.2 Ablation A/B/C

### Kết quả thực nghiệm Kịch bản B (Non-invasive + TC/HDL, không TG)

| Mô hình | CV macro-F1 | CV QWK | Test acc | Test macro-F1 | Balanced acc | Test QWK | Recall VH | F1 VH | AUC OvR | Brier |
|---|---|---|---|---|---|---|---|---|---|---|
| Logistic Regression | **0,7792** | **0,9118** | 0,8507 | 0,8060 | **0,8505** | 0,9269 | **1,0000** | 0,7586 | 0,9765 | 0,2212 |
| Random Forest | 0,7370 | 0,9063 | **0,8539** | 0,7895 | 0,8201 | **0,9299** | 0,8182 | **0,9000** | 0,9745 | 0,2254 |
| XGBoost | 0,7537 | 0,9042 | 0,8459 | **0,8099** | 0,8329 | 0,9264 | **1,0000** | 0,7857 | **0,9773** | **0,2191** |
| CatBoost | 0,7701 | 0,9111 | 0,8459 | 0,7989 | 0,8405 | 0,9276 | **1,0000** | 0,7586 | 0,9764 | 0,2212 |
| MLP | 0,7519 | 0,9042 | 0,8331 | 0,8093 | 0,8355 | 0,9209 | 0,8182 | 0,8571 | 0,9752 | 0,2407 |
| TabNet | 0,7578 | 0,9021 | 0,8250 | 0,7663 | 0,7914 | 0,9163 | 0,7273 | 0,6957 | 0,9737 | 0,2410 |

**Khoảng tin cậy 95% (Bootstrap 2.000 lần lặp):**
* **Test macro-F1:** XGBoost `0,7668–0,8571`; MLP `0,7569–0,8546`; Logistic Regression `0,7618–0,8541`; CatBoost `0,7550–0,8476`; Random Forest `0,7354–0,8434`; TabNet `0,7062–0,8200`.
* **Test QWK:** Random Forest `0,9167–0,9432`; CatBoost `0,9146–0,9411`; Logistic Regression `0,9133–0,9413`; XGBoost `0,9131–0,9398`; MLP `0,9076–0,9338`; TabNet `0,9020–0,9297`.
* **AUC OvR:** XGBoost `0,9716–0,9830`; Logistic Regression `0,9703–0,9825`; CatBoost `0,9705–0,9821`; MLP `0,9692–0,9812`; Random Forest `0,9679–0,9808`; TabNet `0,9674–0,9796`.
* **Brier score:** XGBoost `0,1884–0,2483`; Logistic Regression `0,1911–0,2498`; CatBoost `0,1908–0,2501`; Random Forest `0,1934–0,2568`; MLP `0,2028–0,2774`; TabNet `0,2133–0,2692`.

![Calibration chung - Kịch bản B](figures/calib_B.png)

*Hình 6. Đường cong hiệu chuẩn của 6 mô hình Kịch bản B.*

#### Kết quả đánh giá hiệu chuẩn (Calibration) Kịch bản B (95% CI bootstrap, $B = 2,000$)

| Mô hình | ECE | Intercept | Intercept 95% CI | Slope | Slope 95% CI | Brier đa lớp | Brier 95% CI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 0,0226 | 0,1747 | [-0,039, 0,428] | **1,0369** | [0,806, 1,371] | 0,2212 | [0,1911, 0,2498] |
| Random Forest | 0,0302 | 0,0541 | [-0,187, 0,323] | 0,5562 | [0,360, 0,874] | 0,2254 | [0,1934, 0,2568] |
| XGBoost | **0,0217** | **-0,0444** | [-0,284, 0,213] | 1,0689 | [0,867, 1,363] | **0,2191** | [0,1884, 0,2483] |
| CatBoost | 0,0266 | 0,1172 | [-0,094, 0,367] | 1,2028 | [0,976, 1,501] | 0,2212 | [0,1908, 0,2501] |
| MLP | 0,0643 | -0,7380 | [-0,995, -0,457] | 0,6870 | [0,548, 0,871] | 0,2407 | [0,2028, 0,2774] |
| TabNet | 0,0219 | 0,0780 | [-0,132, 0,313] | 1,1176 | [0,827, 1,523] | 0,2410 | [0,2133, 0,2692] |

![Confusion matrix - Kịch bản B](figures/cfm_B.png)

*Hình 7. Ma trận nhầm lẫn của 6 mô hình Kịch bản B.*

---

### Kết quả thực nghiệm Kịch bản C (Chỉ Non-invasive, không lipid)

| Mô hình | CV macro-F1 | CV QWK | Test acc | Test macro-F1 | Balanced acc | Test QWK | Recall VH | F1 VH | AUC OvR | Brier |
|---|---|---|---|---|---|---|---|---|---|---|
| Logistic Regression | 0,1891 | 0,0620 | 0,2584 | 0,2003 | 0,2604 | 0,0470 | **0,3636** | 0,0625 | 0,5615 | 0,7904 |
| Random Forest | 0,2328 | 0,1442 | 0,3933 | 0,2753 | 0,2632 | 0,1960 | 0,0909 | **0,0641** | 0,5818 | 0,7018 |
| XGBoost | 0,2296 | 0,1178 | **0,4109** | 0,2485 | 0,2499 | 0,1617 | 0,0000 | 0,0000 | 0,5862 | **0,6948** |
| CatBoost | **0,2423** | **0,1643** | 0,3997 | **0,2821** | **0,2650** | **0,2148** | 0,0000 | 0,0000 | **0,6087** | 0,7050 |
| MLP | 0,2330 | 0,1331 | 0,3210 | 0,2337 | 0,2584 | 0,1640 | 0,0909 | 0,0302 | 0,6070 | 0,7623 |
| TabNet | 0,2038 | 0,1046 | 0,3066 | 0,2260 | 0,2071 | 0,1146 | 0,1818 | 0,0645 | 0,5698 | 0,7884 |

**Khoảng tin cậy 95% (Bootstrap 2.000 lần lặp):**
* **Test macro-F1:** CatBoost `0,2465–0,3243`; Random Forest `0,2404–0,3124`; XGBoost `0,2192–0,2777`; MLP `0,2047–0,2644`; TabNet `0,1945–0,2610`; Logistic Regression `0,1733–0,2297`.
* **Test QWK:** CatBoost `0,1430–0,2915`; Random Forest `0,1239–0,2727`; MLP `0,0988–0,2340`; XGBoost `0,0882–0,2355`; TabNet `0,0482–0,1837`; Logistic Regression `-0,0091–0,1010`.
* **AUC OvR:** CatBoost `0,5687–0,6498`; MLP `0,5640–0,6476`; XGBoost `0,5392–0,6315`; Random Forest `0,5395–0,6227`; TabNet `0,5282–0,6105`; Logistic Regression `0,5138–0,6081`.
* **Brier score:** XGBoost `0,6740–0,7158`; Random Forest `0,6856–0,7189`; CatBoost `0,6902–0,7199`; MLP `0,7387–0,7841`; TabNet `0,7620–0,8136`; Logistic Regression `0,7796–0,8013`.

 ![Calibration chung - Kịch bản C](figures/calib_C.png)
 
 *Hình 8. Đường cong hiệu chuẩn của 6 mô hình Kịch bản C.*

#### Kết quả đánh giá hiệu chuẩn (Calibration) Kịch bản C (95% CI bootstrap, $B = 2,000$)

| Mô hình | ECE | Intercept | Intercept 95% CI | Slope | Slope 95% CI | Brier đa lớp | Brier 95% CI |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | **0,0409** | -0,2071 | [-0,391, -0,034] | 0,3305 | [-0,317, 0,961] | 0,7904 | [0,7796, 0,8013] |
| Random Forest | 0,0429 | **-0,0061** | [-0,164, 0,143] | **1,1050** | [0,739, 1,493] | 0,7018 | [0,6856, 0,7189] |
| XGBoost | 0,0527 | -0,2180 | [-0,382, -0,066] | 0,9115 | [0,641, 1,227] | **0,6948** | [0,6740, 0,7158] |
| CatBoost | 0,0427 | 0,1705 | [0,013, 0,330] | 1,3244 | [0,908, 1,768] | 0,7050 | [0,6902, 0,7199] |
| MLP | 0,1163 | -0,5385 | [-0,717, -0,363] | 0,1894 | [-0,002, 0,556] | 0,7623 | [0,7387, 0,7841] |
| TabNet | 0,1475 | -0,6880 | [-0,867, -0,513] | 0,0968 | [-0,096, 0,405] | 0,7884 | [0,7620, 0,8136] |

![Confusion matrix - Kịch bản C](figures/cfm_C.png)

*Hình 9. Ma trận nhầm lẫn của 6 mô hình Kịch bản C.*

### So sánh hiệu năng phân loại qua các kịch bản (A, B, C)

| Mô hình | Macro-F1 (A) | Macro-F1 (B) | Macro-F1 (C) | QWK (A) | QWK (B) | QWK (C) | AUC (A) | AUC (B) | AUC (C) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Logistic Regression | 0,951 | 0,806 | 0,200 | **0,990** | 0,927 | 0,047 | **1,000** | **0,977** | 0,562 |
| Random Forest | 0,886 | 0,790 | 0,275 | 0,951 | **0,930** | 0,196 | 0,993 | 0,975 | 0,582 |
| XGBoost | 0,916 | **0,810** | 0,249 | 0,962 | 0,926 | 0,162 | 0,994 | **0,977** | 0,586 |
| CatBoost | 0,902 | 0,799 | **0,282** | 0,968 | 0,928 | **0,215** | 0,996 | 0,976 | **0,609** |
| MLP | **0,960** | 0,809 | 0,234 | 0,985 | 0,921 | 0,164 | 0,999 | 0,975 | 0,607 |
| TabNet | 0,916 | 0,766 | 0,226 | 0,977 | 0,916 | 0,115 | 0,998 | 0,974 | 0,570 |

**Nhận xét:**

* **Vai trò nền tảng của cặp chỉ số TC và HDL-C (Kịch bản B):** Hai chỉ số Cholesterol toàn phần (`TC`) và `HDL-C` đóng vai trò cốt lõi trong việc định hình ranh giới phân tầng nguy cơ. Ngay cả khi loại bỏ hoàn toàn Triglycerides ở **Kịch bản B**, các mô hình vẫn duy trì được khả năng phân biệt rất cao với `Macro-F1` đạt **0,766–0,810**, `QWK` đạt **0,916–0,930** và `AUC` đạt **0,974–0,977**, chứng tỏ cặp chỉ số `TC–HDL` kết hợp thông tin lâm sàng đã nắm giữ phần lớn thông tin phân biệt giữa các nhóm rối loạn lipid.
* **Vai trò tinh chỉnh ranh giới của Triglycerides (Kịch bản A so với B):** Việc bổ sung chỉ số Triglycerides (`TG`) ở **Kịch bản A** giúp hoàn thiện bức tranh chuyển hóa lipid, đẩy `Macro-F1` lên mức **0,886–0,960**, `QWK` đạt **0,951–0,990** và `AUC` tiệm cận mức tối đa **0,993–1,000** trên tất cả các mô hình (ủng hộ giả thuyết **H1**). Sự cải thiện rõ rệt này cho thấy `TG` đóng vai trò quyết định trong việc giảm nhầm lẫn giữa các phân nhóm nguy cơ kề nhau.
* **Giới hạn của dữ liệu không xâm lấn trong sàng lọc cộng đồng (Kịch bản C):** Khi loại bỏ toàn bộ ba chỉ số xét nghiệm mỡ máu (**Kịch bản C**), hiệu năng phân tầng sụt giảm mạnh về sát ngưỡng ngẫu nhiên (`Macro-F1` đạt **0,200–0,282**, `QWK` đạt **0,047–0,215**, `AUC` đạt **0,562–0,609**) so với kịch bản đầy đủ (ủng hộ giả thuyết **H2**). Mặc dù các đặc trưng nhân trắc học và thông tin lâm sàng cơ bản có chứa tín hiệu phân loại, mức độ thông tin này chưa đủ mạnh để phân tách rạch ròi 5 mức nguy cơ LDL-C. Kết quả này khẳng định xét nghiệm sinh hóa máu là yêu cầu bắt buộc trong chẩn đoán xác định, giúp tránh nguy cơ bỏ sót bệnh nhân thuộc nhóm nguy cơ cao nếu chỉ dựa vào sàng lọc không xâm lấn.
  
### 4.3 SHAP (lớp Very high, kịch bản A)

Thứ hạng trung bình qua 5 mô hình: TC 1,0 · TG 2,4 · HDL 3,0 · huyết áp tâm trương 6,0 · chiều cao 6,0 · thu nhập 6,0 · cánh tay 6,2 · mạch 6,6 · tuổi 7,8. TC đứng đầu ở cả 5 mô hình; 3 biến lipid chiếm 3 hạng đầu ở cả 5 mô hình.

![SHAP beeswarm 5 mô hình](figures/shap_beeswarm_5models_A_veryhigh.png)

*Hình 10. SHAP beeswarm cho lớp Very high, kịch bản A.*

## 5. Kiểm tra rò rỉ dữ liệu

| Kiểm tra | Kết quả | Ý nghĩa |
|---|---|---|
| Pipeline đúng (C, RF) | macro-F1 0,237 | Mốc tham chiếu |
| Rò rỉ (a): chọn đặc trưng trên toàn bộ dữ liệu | 0,203 | Không làm tăng điểm ở dữ liệu này |
| Rò rỉ (b): SMOTE trước khi chia | 0,775 | Thổi phồng hơn 3 lần ⇒ lý do đặt SMOTE trong pipeline |
| Hoán vị nhãn 100 lần (C, RF) | quan sát 0,237; null 0,197 ± 0,013; p = 0,020 | Tín hiệu nhỏ nhưng trên mức ngẫu nhiên |
| Bộ test chống rò rỉ (cell `test_pipeline` trong notebook) | 7 PASS, 1 SKIP (chưa có data dictionary) | Ngưỡng nhãn, lọc cột theo kịch bản, chia tập trước khi fit, bước chọn đặc trưng không dùng cột nhãn |

## 6. Tự đánh giá theo bộ tiêu chuẩn FAIR, TRIPOD+AI và PROBAST+AI

### 6.1 Tiêu chuẩn FAIR — Dữ liệu (FAIR - Data)

| Hạng mục | Nội dung thực hiện | Bằng chứng / Tài liệu đối chiếu |
| :--- | :--- | :--- |
| **Nguồn dữ liệu, phiên bản, ngày tải và mã băm (Checksum)** | Chu kỳ khảo sát **CDC NHANES 2021–2023**, sử dụng các tệp dữ liệu công khai định dạng `.xpt` có hậu tố `_L` (`DEMO_L`, `BMX_L`, `TRIGLY_L`, `TCHOL_L`, `HDL_L`, `SMQ_L`, `PAQ_L`, `SLQ_L`, `BIOPRO_L`, `BPXO_L`). Dữ liệu được tải trực tiếp từ cổng CDC (`wwwn.cdc.gov`) trong khoảng thời gian từ 29/09/2026 đến 03/10/2026. Toàn bộ 10 tệp gốc được kiểm tra tính toàn vẹn bằng mã băm **SHA-256**. | Tệp nhật ký tải dữ liệu `data/raw/download_log.txt`, tệp mã băm `data/CHECKSUMS.txt` và các script tiền xử lý (`download_data.py`, `make_checksums.py`, `data_audit.py`). |
| **Giấy phép / Thỏa thuận sử dụng dữ liệu (Licence / DUA)** | Các tệp dữ liệu công khai (public-use files) do Trung tâm Thống kê Y tế Quốc gia Hoa Kỳ (NCHS/CDC) phát hành miễn phí cho mục đích nghiên cứu. Tuân thủ nghiêm ngặt điều khoản sử dụng dữ liệu của CDC (nghiêm cấm mọi nỗ lực tái định danh người tham gia khảo sát). | Tài liệu quy định bảo mật và tuân thủ dữ liệu (Security & Compliance) trong kho lưu trữ mã nguồn dự án. |
| **Bảng mô tả dữ liệu (Datasheet): quần thể, tiêu chí chọn/loại, định nghĩa biến, đơn vị và hạn chế** | • **Quần thể:** Cư dân Hoa Kỳ dân sự không sống trong các cơ sở tập trung (NHANES 2021–2023).<br>• **Đơn vị phân tích:** Cá nhân người tham gia khảo sát (định danh qua mã `SEQN`).<br>• **Cỡ mẫu:** 3,996 người trong tệp `TRIGLY_L` (phân mẫu nhịn ăn buổi sáng); sau khi làm sạch còn **$n = 3,115$ người trưởng thành ($\ge 18$ tuổi)** có đầy đủ chỉ số LDL-C hợp lệ và BMI nằm trong khoảng $10\text{–}90\text{ kg/m}^2$.<br>• **Tiêu chí chọn/loại:** Loại bỏ các bản ghi khuyết thiếu `LBDLDL` (LDL-C), độ tuổi $< 18$, hoặc chỉ số BMI bất hợp lý; mã hóa các giá trị phản hồi dạng *"Từ chối trả lời / Không biết"* (7, 9, 77, 99, 777, 999...) thành `NaN`.<br>• **Biến số chính & đơn vị:** `LBXTC` (Cholesterol toàn phần, mg/dL), `LBDHDD` (HDL-C, mg/dL), `LBXTLG` và `LBXTLG_log` (Triglyceride và biến đổi log, mg/dL), `LBDLDL` (biến mục tiêu LDL-C 5 phân mức theo NCEP ATP III, mg/dL; tính theo công thức Friedewald/NIH), `BMXBMI` ($\text{kg/m}^2$), huyết áp tâm thu/tâm trương và mạch (`BPXOSY1`, `BPXODI1`, `BPXOPLS1`; mmHg, nhịp/phút), tuổi (`RIDAGEYR`, năm), tỷ số thu nhập trên ngưỡng nghèo (`INDFMPIR`), thời lượng ngủ (`SLD012`, giờ), thời gian ngồi tĩnh tại (`PAD680`, phút/ngày).<br>• **Hạn chế:** Nhãn mục tiêu được tính toán gián tiếp (không đo trực tiếp bằng siêu ly tâm); cỡ mẫu giới hạn ở phân nhóm nhịn ăn buổi sáng; dữ liệu thuộc một chu kỳ khảo sát đơn lẻ; chưa có dữ liệu kiểm chứng trên quần thể người Việt Nam. | Từ điển dữ liệu tự động `data/data_dictionary.md` (62 cột), báo cáo kiểm toán dữ liệu `reports/audit/`, script làm sạch (`build_dataset` với `use_biopro=False`) và nhật ký phân phối nhãn ($n = 3,115$; **62 đặc trưng đầu vào** gồm 4 biến lipid và 58 biến phi lipid). |
| **Ẩn danh hóa dữ liệu** | Hoàn toàn không chứa thông tin định danh cá nhân (PII); chỉ sử dụng mã số công khai ngẫu nhiên `SEQN`; không có họ tên, địa chỉ hay thông tin liên hệ. | Nhật ký kiểm tra an toàn hệ thống và cấu trúc bảng dữ liệu đầu vào (`SEQN` làm khóa nối duy nhất). |

---
#### Bảng đối chiếu phiên bản và mã băm SHA-256 của bộ dữ liệu gốc (CDC NHANES 2021–2023, chu kỳ `_L`)

Toàn bộ các tệp dữ liệu `.xpt` được tải trực tiếp từ cổng công khai của CDC (`wwwn.cdc.gov`) trong giai đoạn 29/09/2026 – 03/10/2026 và lưu mã kiểm tra tính toàn vẹn tại `data/CHECKSUMS.txt`:

| Tên tệp dữ liệu (`.xpt`) | Nhóm biến khảo sát | Mã băm SHA-256 |
| :--- | :--- | :--- |
| `BIOPRO_L.xpt` | Sinh hóa máu chuẩn | `912b345aad6b71d53a3bc299a7f3bb0d5530e9fa5b6e76d2d00103979861a476` |
| `BMX_L.xpt` | Chỉ số nhân trắc học (BMI, chiều cao, cân nặng) | `44440c416d9ad709e8b1708a5975378ab4d5b18edc39eb5015c2ae7186500170` |
| `BPXO_L.xpt` | Huyết áp dao động ký & nhịp tim | `189aa9bed689d2c69cf8d780b01de85073276fea5694dd52cdf696229f9054a6` |
| `DEMO_L.xpt` | Nhân khẩu học & trọng số khảo sát (`WTSAF`) | `ca4374a158b493b8b0163e1388da21d57a18d1b9cecff2aa4e2fa2bec494fe23` |
| `HDL_L.xpt` | Cholesterol HDL (`LBDHDD`) | `c1bb43df5ca366f470b411c043f4aee7ae6552a7f4bca1178bc87b24fb9a7300` |
| `PAQ_L.xpt` | Hoạt động thể chất & thời gian tĩnh tại | `de34acfed4523f10f52bea06e64ed33c8db973cb38d3539eeceb2b68039248c8` |
| `SLQ_L.xpt` | Rối loạn & thời lượng giấc ngủ | `918c3258b2f466ac1cae55ea45330c736dbdc573ee4dc72306e3d2b222764741` |
| `SMQ_L.xpt` | Tình trạng hút thuốc lá | `abbefebfa5585b1e19c079fa14be20c113a4649318070197214b258d05b93c50` |
| `TCHOL_L.xpt` | Cholesterol toàn phần (`LBXTC`) | `5c3312e555bb0706fd97cbd63fcbc9e78f00bda8d2d149732d9dd368169b25d3` |
| `TRIGLY_L.xpt` | Triglyceride & LDL-C mục tiêu (`LBDLDL`) | `77679864c33b98d9b6db528f3a0ac0a15ea34bde9731c04d23bc9801277975f4` |

---
### 6.2 Tiêu chuẩn báo cáo nghiên cứu (Reporting Guideline — TRIPOD+AI)

| Hạng mục | Nội dung thực hiện | Bằng chứng / Tài liệu đối chiếu |
| :--- | :--- | :--- |
| **Khung báo cáo chuẩn áp dụng** | Tuân thủ bảng kiểm **TRIPOD+AI** (Transparent Reporting of a multivariable prediction model for Individual Prognosis Or Diagnosis + Artificial Intelligence). | Cấu trúc bài báo nghiên cứu và toàn bộ phụ lục đánh giá tự kiểm tra này. |
| **Xây dựng mô hình & Cơ chế chống rò rỉ dữ liệu** | • **Chia tách dữ liệu:** Chia phân tầng (Stratified split) theo tỷ lệ **80% tập huấn luyện ($n = 2,492$) / 20% tập kiểm tra độc lập ($n = 623$)** với `random_state = 42`.<br>• **Tiền xử lý & Chọn lọc đặc trưng khép kín trong CV:** Toàn bộ quy trình 6 bước được đóng gói trong `ImbPipeline` và chỉ khớp (`fit`) trên tập huấn luyện của từng fold: (1) Loại biến thiếu $\ge 40\%$; (2) Chuẩn hóa `StandardScaler` + điền khuyết `KNNImputer(k=5)`; (3) Loại biến hằng số (`VarianceThreshold=0`); (4) Lọc đa cộng tuyến tương quan cao (r > 0.85); (5) Lọc hệ số phóng đại phương sai ($\text{VIF} > 10.0$); (6) Chọn lọc hai tầng gồm `SelectKBest` (ANOVA F-test, $K = 15$) kết hợp `SelectFromModel` (Random Forest 200 cây, ngưỡng `0.5 * mean`), rút gọn từ 62 đặc trưng xuống còn **9 đặc trưng tối ưu** ở Kịch bản A.<br>• **Xử lý mất cân bằng lớp:** Áp dụng **SMOTE** (tự động điều chỉnh `k_neighbors` $\le 5$ theo kích thước lớp thiểu số) bên trong từng fold huấn luyện để khắc phục tình trạng lớp *Very high* chỉ chiếm **1.77%** ($n = 55$).<br>• **Hệ thống mô hình & Tinh chỉnh:** Huấn luyện và so sánh **6 mô hình** gồm **Logistic Regression** (mô hình cơ sở tuyến tính - baseline), **Random Forest**, **XGBoost**, **CatBoost**, **MLP** và **TabNet**. Siêu tham số được tối ưu qua `RandomizedSearchCV` (3-fold Stratified CV, `n_iter=20` cho mô hình truyền thống và `n_iter=5` cho TabNet, tối ưu hóa chỉ số `CV macro-F1`). | Mã nguồn quy trình huấn luyện và đánh giá (`ldl_common.py`, `run_analysis.py`), bảng siêu tham số tối ưu và danh sách biến được chọn theo từng kịch bản (A, B, C). | 
| **Đánh giá hiệu năng phân biệt, hiệu chuẩn và kiểm định thống kê** | • **Độ phân biệt (Discrimination):** Báo cáo đầy đủ `macro-F1`, `Quadratic Weighted Kappa (QWK)`, `Accuracy`, `Sensitivity (Recall)`, `Specificity`, `ROC-AUC (OvR)` và `PR-AUC (OvR)` kèm **khoảng tin cậy 95% (95% CI)** ước lượng qua **Stratified Bootstrap 2,000 lần lặp** (`n_boot = 2000`). Bổ sung chỉ số tham khảo có trọng số khảo sát NHANES (`WTSAF`).<br>• **Đánh giá hiệu chuẩn (Calibration):** Đánh giá độ tin cậy xác suất dự báo (top-label confidence calibration) thông qua calibration curve, chỉ số **ECE** (Expected Calibration Error), **Calibration Intercept (CITL)**, **Calibration Slope** và **Multiclass Brier Score** (kèm 95% CI bootstrap).<br>• **So sánh cặp mô hình:** Sử dụng kiểm định **Exact McNemar's test** kết hợp hiệu chỉnh đa kiểm định **Holm–Bonferroni**. | Bảng tổng hợp kết quả đánh giá trên tập test độc lập (`test_metrics`), biểu đồ đường cong hiệu chuẩn (Calibration plots) và ma trận p-value kiểm định McNemar–Holm. | 

---

### 6.3. Đánh giá nguy cơ sai lệch (Risk of Bias — PROBAST+AI)

| Miền đánh giá | Đánh giá nguy cơ sai lệch | Giải trình chi tiết và biện pháp kiểm soát |
| :--- | :--- | :--- |
| **1. Đối tượng tham gia** | **Thấp** | Sử dụng mẫu khảo sát đại diện quốc gia NHANES 2021–2023 với tiêu chí chọn và loại mẫu rõ ràng, nhất quán ($n = 3,115$ người trưởng thành trong phân mẫu nhịn ăn buổi sáng có đầy đủ xét nghiệm lipid). |
| **2. Biến dự báo (Predictors)** | **Thấp** | Toàn bộ 62 đặc trưng đầu vào (nhân trắc học, huyết áp, lối sống, chỉ số lipid nền) được đo lường theo quy trình chuẩn hóa của CDC trước hoặc tại thời điểm lấy mẫu máu, không sử dụng thông tin hậu nghiệm. |
| **3. Biến kết cục (Outcome)** | **Thấp – Trung bình** | Phân tầng 5 mức nguy cơ LDL-C tuân thủ chặt chẽ ngưỡng lâm sàng chuẩn quốc tế **NCEP ATP III** ($<100$, $100\text{–}129$, $130\text{–}159$, $160\text{–}189$, $\ge 190\text{ mg/dL}$). Nguy cơ trung bình xuất phát từ việc giá trị `LBDLDL` trong NHANES được tính toán từ công thức (Friedewald/NIH) thay vì định lượng trực tiếp bằng siêu ly tâm, và kịch bản A có bao gồm các thành phần lipid liên quan (`TC`, `HDL`, `TG`) nên được đối chiếu song song với kịch bản B (loại bỏ TG) và kịch bản C (chỉ dùng biến không xâm lấn) để đánh giá mức độ phụ thuộc. |
| **4. Phân tích dữ liệu** | **Thấp** | Đã loại bỏ hoàn toàn rò rỉ dữ liệu nhờ đóng gói toàn bộ quy trình điền khuyết (`KNNImputer`), chuẩn hóa (`StandardScaler`), chọn lọc đặc trưng (Correlation/VIF/ANOVA/RF) và cân bằng mẫu (`SMOTE`) vào bên trong `ImbPipeline` của từng fold CV. Đánh giá trên tập kiểm tra độc lập 20% hoàn toàn tách biệt, báo cáo đầy đủ cả độ phân biệt (AUC, macro-F1, QWK), độ hiệu chuẩn (ECE, Brier score, Slope/Intercept) và kiểm định ý nghĩa thống kê (Bootstrap 95% CI, McNemar–Holm). |

## 7. Thảo luận và hạn chế

* **Vai trò quyết định của nhóm đặc trưng sinh hóa (Kịch bản A & B):** Các chỉ số lipid đóng vai trò chi phối trong việc phân tầng nguy cơ. Chỉ với TC và HDL kết hợp đặc trưng lâm sàng (kịch bản B), mô hình đã đạt độ chính xác **0,83–0,85**; việc bổ sung Triglycerides (kịch bản A) giúp hoàn thiện thông tin đầu vào, đẩy độ chính xác lên **0,88–0,96**, chứng minh độ nhạy cao của các mô hình trong việc khai thác tương tác đa biến giữa các thành phần mỡ máu.
* **Giá trị thực tiễn từ nhóm đặc trưng không xâm lấn (Kịch bản C):** Các chỉ số nhân trắc học và lâm sàng đơn thuần có chứa tín hiệu phân loại (macro-F1 vượt mức cơ sở) nhưng chưa đủ mạnh để phân tách rạch ròi 5 mức LDL-C. Kết quả này khẳng định vai trò thiết yếu của xét nghiệm sinh hóa trong chẩn đoán chính xác, tránh rủi ro bỏ sót ca bệnh nếu chỉ sàng lọc bằng dữ liệu không xâm lấn.
* **Hạn chế và hướng phát triển:** Nghiên cứu hiện đánh giá trên một lần chia tập dữ liệu độc lập, số mẫu nhóm nguy cơ rất cao (*Very high*) còn hạn chế ($n = 11$) và giải thích mô hình mạng nơ-ron qua xấp xỉ KernelExplainer. Hướng tiếp theo sẽ mở rộng sang dữ liệu LDL-C đo trực tiếp (*direct assay*/*$\beta$-quantification*), tích hợp trọng số khảo sát NHANES và kiểm định chéo trên nhiều chu kỳ dữ liệu để tối ưu khả năng khái quát hóa quần thể.
