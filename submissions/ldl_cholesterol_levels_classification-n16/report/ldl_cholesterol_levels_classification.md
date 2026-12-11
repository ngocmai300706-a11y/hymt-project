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

## A.1 Quản trị dữ liệu theo chuẩn FAIR và Bảng mô tả dữ liệu tóm tắt

Dữ liệu và mã nguồn của nghiên cứu này được tự đánh giá theo các nguyên tắc **FAIR** (*Findable* – Có thể tìm thấy, *Accessible* – Có thể truy cập, *Interoperable* – Có khả năng tương tác, *Reusable* – Có thể tái sử dụng). Toàn bộ các bảng dữ liệu nguồn được thu thập từ bộ dữ liệu công khai **CDC NHANES 2021–2023** (hậu tố chu kỳ `_L`), tải trực tiếp từ cổng dữ liệu của CDC/NCHS (`wwwn.cdc.gov`) trong khoảng thời gian từ ngày 29/09/2026 đến ngày 03/10/2026.

### Bảng A.1. Tóm tắt bằng chứng tuân thủ nguyên tắc FAIR cho bộ dữ liệu NHANES 2021–2023

| Thành phần | NHANES 2021–2023 (Phân mẫu nhịn ăn, $n = 3,115$) |
| :--- | :--- |
| **F (Findable — Có thể tìm thấy)** | Công bố công khai bởi NCHS/CDC (các tệp chu kỳ `_L`: `DEMO_L`, `BMX_L`, `TRIGLY_L`, `TCHOL_L`, `HDL_L`, `SMQ_L`, `PAQ_L`, `SLQ_L`, `BIOPRO_L`, `BPXO_L`); tệp nhật ký tải dữ liệu (`data/raw/download_log.txt`), mã băm SHA-256 của toàn bộ 10 tệp gốc `.xpt` (`data/CHECKSUMS.txt`) và từ điển dữ liệu tự động (`data/data_dictionary.md`) mô tả 62 biến đầu vào được lưu trữ cùng kho mã nguồn. |
| **A (Accessible — Có thể truy cập)** | Dữ liệu công khai mở phục vụ nghiên cứu y tế theo điều khoản sử dụng dữ liệu của NCHS/CDC; không sử dụng biến hạn chế truy cập và nghiêm cấm mọi nỗ lực tái định danh người tham gia khảo sát. |
| **I (Interoperable — Khả năng tương tác)** | Ghép nối qua mã định danh công khai duy nhất của người tham gia (`SEQN`); chuẩn hóa đơn vị đo lường (mg/dL, mmHg, $\text{kg/m}^2$, phút/ngày) và mã hóa biến mục tiêu 5 phân mức thứ tự theo chuẩn NCEP ATP III (từ 0 đến 4). |
| **R (Reusable — Có thể tái sử dụng)** | Hệ thống script tất định khép kín (`download_data.py`, `make_checksums.py`, `data_audit.py`, `ldl_common.py`, `run_analysis.py`) tái lập toàn bộ quá trình tải dữ liệu, kiểm toán tính toàn vẹn, tiền xử lý, huấn luyện mô hình tách biệt theo fold và đánh giá thống kê. |
| **Phiên bản & Mã băm (Checksum)** | Đã xác thực 10 tệp gốc `.xpt` thuộc chu kỳ 2021–2023; các chuỗi băm SHA-256 được ghi nhận tại `data/CHECKSUMS.txt` ngay tại thời điểm tải. Kho mã nguồn sẽ được công bố công khai sau khi bài báo được chấp nhận. |

### Bảng A.2. Mã băm SHA-256 kiểm tra tính toàn vẹn của các tệp nguồn NHANES 2021–2023 (`data/CHECKSUMS.txt`)

| Tên tệp dữ liệu (`.xpt`) | Nhóm biến khảo sát | Mã băm SHA-256 |
| :--- | :--- | :--- |
| `BIOPRO_L.xpt` | Sinh hóa máu chuẩn | `912b345aad6b71d53a3bc299a7f3bb0d5530e9fa5b6e76d2d00103979861a476` |
| `BMX_L.xpt` | Chỉ số nhân trắc học (BMI, chiều cao, cân nặng) | `44440c416d9ad709e8b1708a5975378ab4d5b18edc39eb5015c2ae7186500170` |
| `BPXO_L.xpt` | Huyết áp dao động ký & nhịp tim | `189aa9bed689d2c69cf8d780b01de85073276fea5694dd52cdf696229f9054a6` |
| `DEMO_L.xpt` | Nhân khẩu học & trọng số mẫu nhịn ăn (`WTSAF`) | `ca4374a158b493b8b0163e1388da21d57a18d1b9cecff2aa4e2fa2bec494fe23` |
| `HDL_L.xpt` | Cholesterol HDL (`LBDHDD`) | `c1bb43df5ca366f470b411c043f4aee7ae6552a7f4bca1178bc87b24fb9a7300` |
| `PAQ_L.xpt` | Hoạt động thể chất & thời gian tĩnh tại | `de34acfed4523f10f52bea06e64ed33c8db973cb38d3539eeceb2b68039248c8` |
| `SLQ_L.xpt` | Rối loạn & thời lượng giấc ngủ | `918c3258b2f466ac1cae55ea45330c736dbdc573ee4dc72306e3d2b222764741` |
| `SMQ_L.xpt` | Tình trạng hút thuốc lá | `abbefebfa5585b1e19c079fa14be20c113a4649318070197214b258d05b93c50` |
| `TCHOL_L.xpt` | Cholesterol toàn phần (`LBXTC`) | `5c3312e555bb0706fd97cbd63fcbc9e78f00bda8d2d149732d9dd368169b25d3` |
| `TRIGLY_L.xpt` | Triglyceride & biến mục tiêu LDL-C (`LBDLDL`) | `77679864c33b98d9b6db528f3a0ac0a15ea34bde9731c04d23bc9801277975f4` |

### Bảng A.3. Bảng mô tả dữ liệu tóm tắt (Condensed Dataset Datasheet)

| Hạng mục | Chi tiết |
| :--- | :--- |
| **Mục tiêu (Motivation)** | Xây dựng và đối sánh quy trình học máy không rò rỉ dữ liệu cho bài toán phân tầng nguy cơ tim mạch 5 mức theo LDL-C xuyên suốt các kịch bản giảm dần đặc trưng lâm sàng (**Kịch bản A–C**). |
| **Cấu trúc mẫu (Composition)** | $N = 3,115$ người tham gia trưởng thành nhịn ăn ($\ge 18$ tuổi, có chỉ số `LBDLDL` hợp lệ và BMI nằm trong khoảng $10\text{–}90\text{ kg/m}^2$, được lọc từ 3,996 đối tượng thuộc phân mẫu nhịn ăn buổi sáng trong tệp `TRIGLY_L`; các mã phản hồi đặc biệt như từ chối/không biết `7, 9, 77, 99, 777, 999` được mã hóa lại thành `NaN`) tổng hợp từ 10 mô-đun NHANES; gồm **62 biến dự báo ứng viên** (4 chỉ số lipid và 58 biến phi lipid). |
| **Thu thập dữ liệu (Collection)** | Khảo sát cắt ngang đại diện cấp quốc gia do NCHS/CDC thực hiện tại Hoa Kỳ (giai đoạn 2021–2023) theo quy trình chuẩn hóa tại Trung tâm Khám lưu động (MEC) và xét nghiệm phòng thí nghiệm. |
| **Mục đích khuyến nghị** | Nghiên cứu học thuật về phân tầng nguy cơ lâm sàng, đối sánh hiệu năng khi loại trừ dần đặc trưng (feature-ablation) và kiểm toán phương pháp chống rò rỉ dữ liệu. |
| **Hạn chế (Limitations)** | Thiết kế cắt ngang đơn quần thể, chưa có kiểm chứng độc lập bên ngoài (bao gồm việc chưa có dữ liệu trên quần thể người Việt Nam); mất cân bằng lớp nghiêm trọng với phân nhóm LDL-C *Very high* rất nhỏ ($n = 55$ tổng thể; chiếm **1.77%**, và $n = 11$ trong tập kiểm tra), dẫn đến khoảng tin cậy rộng hơn ở các phân tầng cực trị; giá trị mục tiêu phản ánh phép suy xuất lipid tuyến tính chuẩn hóa (*standardized linear lipid derivation*) thay vì định lượng trực tiếp bằng phương pháp siêu ly tâm. |
| **Bảo mật & Đạo đức** | Dữ liệu công khai đã được ẩn danh hoàn toàn, chỉ giữ lại mã định danh ngẫu nhiên `SEQN`; không lưu trữ hay xử lý họ tên, tọa độ địa lý hoặc thông tin liên hệ cá nhân. |

---

## 6.2 TRIPOD+AI — Bảng kiểm báo cáo 27 mục

Do nghiên cứu này phát triển và kiểm định nội bộ các mô hình dự báo có giám sát cho bài toán phân tầng nguy cơ lâm sàng đa lớp, bộ tiêu chuẩn **TRIPOD+AI** (27 mục; D = phát triển mô hình, E = đánh giá mô hình) là khung chuẩn báo cáo phù hợp thay vì các hướng dẫn độ chính xác chẩn đoán (STARD-AI) hay triển khai lâm sàng giai đoạn sớm (DECIDE-AI). Bảng A.4 đối chiếu từng mục của TRIPOD+AI với các phần tương ứng trong bài báo theo 4 mức trạng thái: **Yes** (Báo cáo đầy đủ), **Partial** (Báo cáo một phần), **No** (Chưa báo cáo) và **N/A** (Không áp dụng).

### Bảng A.4. Đối chiếu mức độ tuân thủ TRIPOD+AI (27 mục)

| Mục | Tóm tắt yêu cầu báo cáo | Vị trí trong báo cáo Git | Trạng thái |
| :--- | :--- | :--- | :--- |
| **1** | Tiêu đề: xác định rõ việc phát triển/đánh giá mô hình, quần thể mục tiêu và biến kết cục | Phần mở đầu (Tiêu đề) | **Yes** |
| **2** | Tóm tắt cấu trúc theo chuẩn TRIPOD+AI for Abstracts | Phần mở đầu | **Partial** (định dạng README súc tích; nêu mục tiêu, dữ liệu và tính tái lập) |
| **3a** | Bối cảnh y tế, vai trò chẩn đoán/tiên lượng và các mô hình hiện có | Mục 1 (Bài toán & Ma trận bằng chứng) | **Yes** (tổng hợp 13 nghiên cứu và 4 khoảng trống G1–G4) |
| **3b** | Quần thể mục tiêu, lộ trình chăm sóc lâm sàng và đối tượng sử dụng dự kiến | Mục 1, Mục 7 | **Partial** (xác định người trưởng thành $\ge 18$ tuổi; định hướng sàng lọc cộng đồng) |
| **3c** | Các bất bình đẳng sức khỏe đã biết giữa các phân nhóm nhân khẩu học | Mục 1 (Ma trận bằng chứng) | **Partial** (đề cập qua các nghiên cứu dịch tễ NHANES/KNHANES/MASHAD) |
| **4** | Mục tiêu nghiên cứu: phát triển mô hình, kiểm định hay cả hai | Mục 1 (Giả thuyết H1, H2) | **Yes** |
| **5a** | Nguồn dữ liệu, lý do lựa chọn và tính đại diện | Mục 2, Mục 6 (Bảng A.1) | **Yes** (CDC NHANES 2021–2023, 10 tệp `.xpt` chu kỳ `_L`) |
| **5b** | Thời gian nghiên cứu, giai đoạn thu tuyển và kết thúc theo dõi | Mục 6 (Bảng A.1, A.3) | **Yes** (khảo sát cắt ngang 2021–2023; tải dữ liệu 29/09–03/10/2026) |
| **6a** | Bối cảnh nghiên cứu, số lượng và địa điểm các trung tâm | Mục 6 (Bảng A.3) | **Yes** (khảo sát MEC đa điểm cấp quốc gia tại Hoa Kỳ) |
| **6b** | Tiêu chí lựa chọn và loại trừ đối tượng | Mục 2 | **Yes** (có LDL-C hợp lệ, tuổi $\ge 18$, BMI $10\text{–}90\text{ kg/m}^2$; $3,996 \rightarrow 3,115$) |
| **6c** | Các điều trị đã nhận và cách thức xử lý trong mô hình | Mục 2 | **Partial** (loại biến cờ/định danh theo miền; giữ lại các biến lâm sàng số hợp lệ) |
| **7** | Tiền xử lý dữ liệu, kiểm soát chất lượng và tính nhất quán giữa các nhóm | Mục 2, Mục 3, Mục 5 | **Yes** (mã hóa giá trị từ chối/không biết thành `NaN`, kiểm toán cột và bộ test `test_pipeline`) |
| **8a** | Định nghĩa biến kết cục, khung thời gian và phương pháp đánh giá | Mục 1, Mục 2 | **Yes** (5 phân mức NCEP ATP III: $<100, 100\text{–}129, 130\text{–}159, 160\text{–}189, \ge 190\text{ mg/dL}$) |
| **8b** | Trình độ chuyên môn và đặc điểm của người đánh giá kết cục | — | **N/A** (suy xuất từ xét nghiệm chuẩn hóa của phòng thí nghiệm CDC) |
| **8c** | Làm mù (blinding) trong đánh giá kết cục | — | **N/A** (đo lường tự động trong phòng thí nghiệm) |
| **9a** | Lựa chọn các biến dự báo ứng viên ban đầu | Mục 2, Mục 3 | **Yes** (62 biến chia thành 3 kịch bản: A = 62, B = 60, C = 58) |
| **9b** | Định nghĩa biến dự báo và thời điểm đo lường | Mục 2, Mục 3, Mục 6 | **Yes** (đo tại lần khám MEC ban đầu; liệt kê trong Bảng A.1 & A.3) |
| **9c** | Làm mù/đánh giá các biến dự báo | — | **N/A** (bộ câu hỏi chuẩn hóa, nhân trắc học và xét nghiệm) |
| **10** | Luận giải cỡ mẫu nghiên cứu | Mục 2, Mục 7 | **Partial** (cố định theo phân mẫu nhịn ăn NHANES; nêu rõ hạn chế $n = 11$ ca *Very high* ở tập test) |
| **11** | Xử lý dữ liệu khuyết thiếu | Mục 3 | **Yes** (loại biến thiếu $\ge 40\%$; điền khuyết `KNNImputer` với $k = 5$ trong từng fold) |
| **12a** | Cách sử dụng dữ liệu và chiến lược chia tập huấn luyện/kiểm tra | Mục 3 | **Yes** (chia phân tầng 80/20: train $n = 2,492$ / test $n = 623$; `random_state = 42`) |
| **12b** | Biến đổi và chuẩn hóa các biến dự báo | Mục 3 | **Yes** (`ImbPipeline`: `StandardScaler`, `VarianceThreshold`, $|r| > 0,85$, $\text{VIF} > 10$, `SelectKBest(k=15)` + `SelectFromModel` RF $\rightarrow$ 9 biến ở A/B, 10 biến ở C) |
| **12c** | Các loại mô hình, bước xây dựng, tinh chỉnh và kiểm định nội bộ | Mục 3 | **Yes** (Logistic Regression, RF, XGBoost, CatBoost, MLP, TabNet; 5-fold Stratified CV trên tập train) |
| **12d** | Tính không đồng nhất giữa các cụm (bệnh viện, khu vực) | Mục 7 | **Partial** (khảo sát quốc gia đơn nhất; tích hợp trọng số `WTSAF` và đa chu kỳ nêu ở hướng phát triển) |
| **12e** | Các thước đo hiệu năng, biểu đồ và so sánh mô hình | Mục 3, Mục 4 (4.1–4.2) | **Yes** (`accuracy`, `macro-F1`, `balanced acc`, `QWK`, `Recall/F1 VH`, `AUC OvR`, `Brier`, McNemar–Holm) |
| **12f** | Cập nhật hoặc tái hiệu chuẩn mô hình | Mục 4 (4.1–4.2) | **Partial** (đánh giá hiệu chuẩn qua đường cong calibration, ECE, Intercept, Slope, Brier score) |
| **12g** | Phương pháp tính toán dự đoán trong quá trình đánh giá | Mục 3, Mục 4 | **Yes** (dự đoán nhãn đa lớp trực tiếp và xuất xác suất lớp để tính AUC/Brier/Calibration) |
| **13** | Xử lý mất cân bằng lớp | Mục 3, Mục 5 | **Yes** (`SMOTE` với $k$ thích ứng theo lớp nhỏ nhất đặt bên trong từng fold của `ImbPipeline`) |
| **14** | Phương pháp đánh giá tính công bằng và phân tích dưới nhóm | Mục 1 (G1), Mục 7 | **No** (chưa tách bảng hiệu năng theo phân nhóm nhân khẩu học; ghi nhận ở hướng mở rộng đa quần thể) |
| **15** | Định dạng đầu ra mô hình và lựa chọn ngưỡng phân loại | Mục 1, Mục 3 | **Yes** (phân loại trực tiếp 5 phân mức nguy cơ ATP III; đối chiếu thêm mốc công thức Friedewald) |
| **16** | Sự khác biệt giữa dữ liệu phát triển và dữ liệu đánh giá | Mục 3 | **Yes** (tập test 20% giữ lại phân tầng từ cùng quần thể NHANES 2021–2023) |
| **17** | Phê duyệt đạo đức và sự đồng thuận của người tham gia | Mục 6 (Bảng A.1, A.3) | **Yes** (dữ liệu công khai NCHS/CDC đã ẩn danh hoàn toàn qua `SEQN`) |
| **18a** | Nguồn tài trợ | — | **N/A** (đồ án nghiên cứu học thuật của nhóm sinh viên, không nhận tài trợ bên ngoài) |
| **18b** | Xung đột lợi ích | — | **N/A** (nhóm tác giả không có xung đột lợi ích) |
| **18c** | Tính sẵn có của đề cương nghiên cứu | — | **No** (không công bố đề cương tiền đăng ký riêng) |
| **18d** | Đăng ký nghiên cứu | — | **No** (không đăng ký trên sổ bộ thử nghiệm lâm sàng) |
| **18e** | Tuyên bố chia sẻ dữ liệu | Phần mở đầu, Mục 6 | **Yes** (dữ liệu công khai CDC và mã băm SHA-256 trong `data/CHECKSUMS.txt`) |
| **18f** | Tuyên bố chia sẻ mã nguồn | Phần mở đầu, Mục 6 | **Yes** (toàn bộ script trong `src/`, `seed 42` và hướng dẫn tái lập trong `README.md`) |
| **19** | Sự tham gia của bệnh nhân và cộng đồng | — | **No** (phân tích thứ cấp từ dữ liệu khảo sát công khai) |
| **20a** | Lưu đồ người tham gia và số lượng có/không có biến kết cục | Mục 2 | **Yes** ($3,996 \rightarrow 3,115$ mẫu hợp lệ; báo cáo đầy đủ số lượng và tỷ lệ 5 lớp mục tiêu) |
| **20b** | Đặc điểm người tham gia và tóm tắt dữ liệu khuyết thiếu | Mục 2, Mục 3 | **Partial** (báo cáo số biến bị loại do thiếu $\ge 40\%$; chưa kèm bảng thống kê nhân khẩu học nền) |
| **20c** | So sánh phân bố giữa tập huấn luyện và tập kiểm tra | Mục 3 | **Yes** (chia phân tầng `stratify=y` bảo toàn tỷ lệ 5 lớp: 2,492 train / 623 test) |
| **21** | Số lượng người tham gia và biến cố trong từng phân tích | Mục 2, Mục 3, Mục 4 | **Yes** (báo cáo xuyên suốt 3 kịch bản A, B, C với $n = 623$ test và $11$ ca *Very high*) |
| **22** | Đặc tả đầy đủ của mô hình cho dự đoán cá thể | Phần mở đầu, Mục 3 | **Yes** (công bố đầy đủ kiến trúc pipeline, siêu tham số và mã nguồn trong `src/`) |
| **23a** | Ước lượng hiệu năng kèm khoảng tin cậy 95% (95% CI), bao gồm các dưới nhóm | Mục 4 (4.1–4.2) | **Yes** (báo cáo 95% CI qua 2,000 lần lặp stratified bootstrap cho các chỉ số chính và hiệu chuẩn) |
| **23b** | Tính không đồng nhất hiệu năng giữa các cụm | Mục 7 | **No** (chưa chạy đánh giá có trọng số `WTSAF`; đề xuất ở bước phát triển tiếp theo) |
| **24** | Kết quả cập nhật/tái hiệu chuẩn mô hình | Mục 4 (4.1–4.2) | **Partial** (báo cáo các chỉ số hiệu chuẩn ECE, Intercept, Slope, Brier; không tái hiệu chuẩn hậu nghiệm) |
| **25** | Diễn giải kết quả, bao gồm tính công bằng và giá trị ứng dụng lâm sàng | Mục 4, Mục 7 | **Yes** (diễn giải SHAP, vai trò TC/HDL/TG và giới hạn của dữ liệu không xâm lấn) |
| **26** | Hạn chế, nguồn gây sai lệch và khả năng khái quát hóa | Mục 6 (A.3), Mục 7 | **Yes** (nêu rõ hạn chế đơn lần chia tập, cỡ mẫu lớp *Very high* nhỏ và thiếu kiểm định ngoài) |
| **27a** | Xử lý dữ liệu đầu vào kém chất lượng khi triển khai thực tế | Mục 7 | **No** (nghiên cứu đối sánh thuật toán; chưa triển khai thành công cụ lâm sàng) |
| **27b** | Yêu cầu tương tác người dùng và chuyên môn lâm sàng cần thiết | Mục 7 | **Partial** (nhấn mạnh vai trò hỗ trợ sàng lọc, cần xét nghiệm sinh hóa để chẩn đoán xác định) |
| **27c** | Các bước nghiên cứu tiếp theo cho tính ứng dụng lâm sàng | Mục 7 | **Yes** (mở rộng sang dữ liệu đo trực tiếp $\beta$-quantification, tích hợp trọng số NHANES và kiểm định đa chu kỳ) |

---

## 6.3 PROBAST+AI — Đánh giá nguy cơ sai lệch và tính ứng dụng

Nguy cơ sai lệch (*risk of bias*) và tính ứng dụng (*applicability*) được tự đánh giá bằng công cụ **PROBAST+AI** trên 4 miền, sử dụng các mã tín hiệu tiêu chuẩn: **Y** (*Có*), **PY** (*Có thể có*), **PN** (*Có thể không*), **N** (*Không*) và **NI** (*Không có thông tin*).

### Bảng A.5. Đánh giá nguy cơ sai lệch PROBAST+AI trên 4 miền

| Miền đánh giá | Phát hiện đánh giá chính | Kết luận mức độ rủi ro |
| :--- | :--- | :--- |
| **1. Đối tượng tham gia & Nguồn dữ liệu** | Xác định rõ ràng phân mẫu người trưởng thành nhịn ăn NHANES 2021–2023 ($n = 3,115$) với việc chia tách dữ liệu ở cấp độ cá nhân duy nhất `SEQN` (**Y**). Tuy nhiên, thiết kế khảo sát cắt ngang đơn quần thể tại Hoa Kỳ chưa có kiểm chứng ngoại suy làm hạn chế khả năng khái quát hóa sang các quần thể khác (Mục IV-D). | **Nguy cơ sai lệch thấp**; Lo ngại mức trung bình về tính ứng dụng |
| **2. Biến dự báo (Predictors)** | Toàn bộ 62 biến dự báo ứng viên được đo lường theo quy trình chuẩn hóa của CDC trước hoặc cùng thời điểm lấy mẫu máu (**Y**). Các bước chuẩn hóa, điền khuyết KNN, lọc tương quan/VIF và chọn lọc đặc trưng hai tầng (`SelectKBest` + `SelectFromModel`) được khớp hoàn toàn bên trong các fold huấn luyện (**Y**). | **Nguy cơ sai lệch thấp** |
| **3. Biến kết cục (Outcome)** | Các phân tầng kết cục tuân thủ ngưỡng lâm sàng chuẩn NCEP ATP III ($<100$, $100\text{–}129$, $130\text{–}159$, $160\text{–}189$, $\ge 190\text{ mg/dL}$) (**Y**). Tuy nhiên, giá trị `LBDLDL` phản ánh phép suy xuất lipid tuyến tính chuẩn hóa (*standardized linear lipid derivation*) thay vì đo trực tiếp bằng siêu ly tâm, do đó nghiên cứu đánh giá song song trên **3 kịch bản A, B và C** (**PY**). | **Nguy cơ sai lệch thấp – trung bình** |
| **4. Phân tích dữ liệu (Analysis)** | Tập kiểm tra giữ lại 20% phân tầng chỉ được sử dụng một lần duy nhất; siêu tham số tinh chỉnh qua 3-fold Stratified CV; thực hiện 2,000 lần lặp bootstrap 95% CI, kiểm định Exact McNemar–Holm và kiểm định hoán vị nhãn (`macro-F1 = 0.237` so với phân phối rỗng $0.197 \pm 0.013$, $p = 0.02$); có 8 bài kiểm thử đơn vị tự động ngăn chặn rò rỉ dữ liệu (**Y**). Tuy nhiên, phân tầng nguy cơ *Very high* chỉ có $n = 11$ ca kiểm tra, chưa tính cỡ mẫu tiên nghiệm và chưa thực hiện phân tích đường cong quyết định (**PN**). | **Nguy cơ sai lệch thấp – trung bình** *(Thấp về kiểm soát rò rỉ dữ liệu)* |

Nhìn chung, nguy cơ sai lệch phân tích ở mức **Thấp – Trung bình**: các cơ chế bảo vệ tự động của quy trình và việc đóng gói khép kín trong `ImbPipeline` đã loại bỏ hoàn toàn hiện tượng rò rỉ dữ liệu, trong khi các hạn chế còn lại bắt nguồn từ cấu trúc bộ dữ liệu — cụ thể là cỡ mẫu nhỏ ở phân tầng nguy cơ cực trị ($n = 11$ trong tập test) và việc thiếu kiểm định trên quần thể độc lập bên ngoài.

### Bảng A.6. Kiểm toán các lỗi phương pháp luận phổ biến

| Lỗi phương pháp luận phổ biến | Trạng thái trong nghiên cứu hiện tại |
| :--- | :--- |
| **Rò rỉ dữ liệu do tiền xử lý / SMOTE / chọn đặc trưng trước khi chia tập** | **Đã ngăn chặn.** Được xác minh qua 8 bài kiểm thử đơn vị tự động và `ImbPipeline`; thực nghiệm cố tình áp dụng SMOTE trước khi chia tập với mô hình RF xác nhận mức tăng ảo của hiệu năng (`macro-F1` tăng vọt từ $0.24 \rightarrow 0.78$ ở Kịch bản C), trong khi việc chọn đặc trưng trước khi chia tập không làm tăng chỉ số này ($0.20$). |
| **Chia dữ liệu theo dòng thay vì chia theo cá nhân người tham gia** | **Đã ngăn chặn.** Mỗi người tham gia (`SEQN`) chỉ xuất hiện một lần duy nhất; tỷ lệ chia phân tầng 80/20 ($n = 2,492$ train / $n = 623$ test) được áp đặt nghiêm ngặt ở cấp độ cá nhân. |
| **Sử dụng biến dự báo hậu nghiệm / thông tin tương lai** | **Đã ngăn chặn.** Toàn bộ biến dự báo đều xuất phát từ cùng một chu kỳ khám ban đầu; bộ lọc cột tự động loại bỏ hoàn toàn các biến suy xuất từ LDL-C. |
| **Chồng lấn toán học giữa biến mục tiêu và biến dự báo** | **Đã kiểm soát qua phân tích loại trừ.** Được tách bạch rõ ràng thông qua việc đánh giá 3 kịch bản loại trừ đặc trưng lũy tiến (**Kịch bản A–C**) và đối sánh khả năng phân tách tuyến tính bằng hồi quy Ridge. |
| **Nhãn kết cục thay thế chưa được thẩm định lâm sàng độc lập** | **Đã ghi nhận.** Sử dụng các giá trị xét nghiệm lipid chuẩn hóa của CDC mà không có đối chiếu hồ sơ bệnh án lâm sàng độc lập. |

---

## A.4 Tóm tắt nhanh kết quả kiểm toán

Tóm lại, công tác quản trị dữ liệu được ghi nhận đầy đủ thông qua bảng mô tả dữ liệu có cấu trúc (**Bảng A.3**), ẩn danh hóa nghiêm ngặt (chỉ sử dụng mã `SEQN`) và lưu trữ mã băm SHA-256 cho toàn bộ 10 tệp dữ liệu nguồn NHANES tại `data/CHECKSUMS.txt` (**Bảng A.1–A.2**). Nội dung báo cáo tuân thủ toàn bộ 27 tiêu chí của **TRIPOD+AI** (**Bảng A.4**), bao gồm đầy đủ phê duyệt đạo đức, nguồn tài trợ và tuyên bố xung đột lợi ích. Về mặt phương pháp luận, việc chia tập ở cấp độ cá nhân, tiền xử lý khép kín theo từng fold (`ImbPipeline`), 8 bài kiểm thử đơn vị tự động chống rò rỉ dữ liệu, kiểm định hoán vị nhãn ($p = 0.02$) và các phân tích độ nhạy đã đảm bảo tính giá trị nội tại cao; trong khi kiểm chứng ngoại suy đa trung tâm, ước lượng cỡ mẫu chính thức và phân tích đường cong quyết định (*decision-curve analysis*) là những ưu tiên hàng đầu cho hướng phát triển tiếp theo.

## 7. Thảo luận và hạn chế

* **Vai trò quyết định của nhóm đặc trưng sinh hóa (Kịch bản A & B):** Các chỉ số lipid đóng vai trò chi phối trong việc phân tầng nguy cơ. Chỉ với TC và HDL kết hợp đặc trưng lâm sàng (kịch bản B), mô hình đã đạt độ chính xác **0,83–0,85**; việc bổ sung Triglycerides (kịch bản A) giúp hoàn thiện thông tin đầu vào, đẩy độ chính xác lên **0,88–0,96**, chứng minh độ nhạy cao của các mô hình trong việc khai thác tương tác đa biến giữa các thành phần mỡ máu.
* **Giá trị thực tiễn từ nhóm đặc trưng không xâm lấn (Kịch bản C):** Các chỉ số nhân trắc học và lâm sàng đơn thuần có chứa tín hiệu phân loại (macro-F1 vượt mức cơ sở) nhưng chưa đủ mạnh để phân tách rạch ròi 5 mức LDL-C. Kết quả này khẳng định vai trò thiết yếu của xét nghiệm sinh hóa trong chẩn đoán chính xác, tránh rủi ro bỏ sót ca bệnh nếu chỉ sàng lọc bằng dữ liệu không xâm lấn.
* **Hạn chế và hướng phát triển:** Nghiên cứu hiện đánh giá trên một lần chia tập dữ liệu độc lập, số mẫu nhóm nguy cơ rất cao (*Very high*) còn hạn chế ($n = 11$) và giải thích mô hình mạng nơ-ron qua xấp xỉ KernelExplainer. Hướng tiếp theo sẽ mở rộng sang dữ liệu LDL-C đo trực tiếp (*direct assay*/*$\beta$-quantification*), tích hợp trọng số khảo sát NHANES và kiểm định chéo trên nhiều chu kỳ dữ liệu để tối ưu khả năng khái quát hóa quần thể.
