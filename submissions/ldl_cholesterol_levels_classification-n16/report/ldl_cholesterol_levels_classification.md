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

### Thảo luận và Kết luận chính

* **Lý giải hiệu năng mức trần và kiểm soát *incorporation bias* (Kịch bản A & B):**
  Hiệu năng đạt mức gần tuyệt đối khi nhãn phân loại được suy xuất từ các thành phần sinh hóa đầu vào cũng được ghi nhận trong nghiên cứu của Ahmed et al. (2026) ($R^2 \approx 0,996\text{–}1,000$), cho thấy *incorporation bias* (thiên lệch tích hợp) là đặc tính cố hữu khi sử dụng LDL-C tính toán làm nhãn mục tiêu. Do đó, nghiên cứu này xác định **Kịch bản A** (độ chính xác **0,88–0,96**) là **ngưỡng trần tham chiếu (upper-bound benchmark)** để kiểm chứng khả năng khai thác tương tác đa biến của mô hình. Đồng thời, **Kịch bản B** (đạt độ chính xác **0,83–0,85** khi khuyết thiếu TG) chứng minh rằng các đặc trưng TC và HDL kết hợp thông tin lâm sàng đã chi phối phần lớn năng lực phân tầng nguy cơ ngay cả trong điều kiện thiếu hụt đầy đủ bộ xét nghiệm.

* **Giá trị thực tiễn cốt lõi từ dữ liệu không xâm lấn (Kịch bản C):**
  Kết luận ứng dụng trọng tâm của nghiên cứu được rút ra từ **Kịch bản C**: mặc dù *macro-F1* của các mô hình cho thấy sự tồn tại của tín hiệu phân loại từ các đặc trưng nhân trắc học và lâm sàng (ủng hộ **H1**), độ chính xác tổng thể còn hạn chế để tách biệt rạch ròi 5 phân nhóm LDL-C. Phát hiện này cung cấp bằng chứng định lượng quan trọng cho thực hành y tế dự phòng, khẳng định rằng dữ liệu không xâm lấn **chưa thể thay thế xét nghiệm sinh hóa máu** trong việc phân tầng chính xác mức độ rối loạn lipid, qua đó giúp tránh rủi ro bỏ sót bệnh nhân nguy cơ cao nếu chỉ dựa vào sàng lọc cơ bản.

* **Hạn chế và Hướng phát triển tiếp theo:**
  Nghiên cứu hiện đánh giá trên một lần phân chia dữ liệu độc lập, với cỡ mẫu ở nhóm nguy cơ rất cao (*Very high*) còn hạn chế ($n = 11$ trên tập kiểm tra) và sử dụng xấp xỉ *KernelExplainer* để giải thích các mô hình mạng nơ-ron (MLP, TabNet). Trong các nghiên cứu tiếp theo, khung thực nghiệm sẽ được mở rộng sang **dữ liệu nhãn LDL-C đo trực tiếp** (*direct assay* hoặc *$\beta$-quantification*) nhằm loại bỏ hoàn toàn *incorporation bias* và đánh giá thực chất vai trò của TG, kết hợp áp dụng **trọng số khảo sát phức hợp của NHANES** và kiểm định chéo đa chu kỳ để tăng cường khả năng suy rộng trên quy mô quần thể.

Ma trận bằng chứng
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

Khoảng trống 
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

## 4. Kết quả

### 4.1 Kịch bản A (tập test n = 623)

| Mô hình | CV macro-F1 | CV QWK | Test acc | Test macro-F1 | Balanced acc | Test QWK | Recall VH | F1 VH |
|---|---|---|---|---|---|---|---|---|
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
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Random Forest | 0,7940 | 0,7465 | 0,2265 | 0,8764 | 0,8283 | 0,3820 | 0,7319 | --- | --- | --- | --- | --- |
| XGBoost | 0,8557 | 0,7417 | 0,2198 | 0,9390 | 0,8427 | 0,3836 | 0,7287 | --- | --- | --- | --- | --- |
| CatBoost | 0,8746 | 0,7572 | 0,2268 | 0,9326 | 0,8427 | 0,4173 | 0,7737 | --- | --- | --- | --- | --- |
| MLP | 0,9012 | 0,7472 | 0,2271 | 0,9551 | 0,8491 | 0,3531 | 0,7673 | --- | --- | --- | --- | --- |
| TabNet | 0,8978 | 0,7633 | 0,1982 | 0,9518 | 0,8395 | 0,2520 | 0,7913 | --- | --- | --- | --- | --- |


- Hai chỉ số Cholesterol toàn phần (TC) và HDL-C đóng vai trò nền tảng trong việc định hình ranh giới phân tầng nguy cơ. Ngay cả khi loại bỏ hoàn toàn Triglycerides ở **Kịch bản B**, các mô hình vẫn duy trì được độ chính xác ở mức **0,83–0,85**, chứng tỏ cặp chỉ số TC–HDL kết hợp thông tin lâm sàng đã nắm giữ phần lớn thông tin phân biệt giữa các nhóm rối loạn lipid.
- **Vai trò tinh chỉnh ranh giới của Triglycerides (Kịch bản A so với B):**
   Việc bổ sung chỉ số Triglycerides (TG) ở **Kịch bản A** giúp hoàn thiện bức tranh chuyển hóa lipid, đẩy độ chính xác lên mức **0,88–0,96** và cải thiện có ý nghĩa thống kê chỉ số *macro-F1* trên tất cả các mô hình (ủng hộ giả thuyết **H1**). Sự cải thiện này cho thấy TG đóng vai trò quan trọng trong việc giảm nhầm lẫn giữa các phân nhóm nguy cơ kề nhau.
- **Giới hạn của dữ liệu không xâm lấn trong sàng lọc cộng đồng (Kịch bản C):**
   Khi loại bỏ toàn bộ ba chỉ số xét nghiệm mỡ máu (**Kịch bản C**), hiệu năng phân tầng sụt giảm đáng kể so với kịch bản đầy đủ (ủng hộ giả thuyết **H2**). Mặc dù các đặc trưng nhân trắc học và thông tin lâm sàng cơ bản có chứa tín hiệu phân loại, mức độ thông tin này chưa đủ mạnh để phân tách rạch ròi 5 mức nguy cơ LDL-C. Kết quả này khẳng định xét nghiệm sinh hóa máu là yêu cầu bắt buộc trong chẩn đoán xác định, giúp tránh nguy cơ bỏ sót bệnh nhân thuộc nhóm nguy cơ cao nếu chỉ dựa vào sàng lọc không xâm lấn.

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

* **Vai trò quyết định của nhóm đặc trưng sinh hóa (Kịch bản A & B):** Các chỉ số lipid đóng vai trò chi phối trong việc phân tầng nguy cơ. Chỉ với TC và HDL kết hợp đặc trưng lâm sàng (kịch bản B), mô hình đã đạt độ chính xác **0,83–0,85**; việc bổ sung Triglycerides (kịch bản A) giúp hoàn thiện thông tin đầu vào, đẩy độ chính xác lên **0,88–0,96**, chứng minh độ nhạy cao của các mô hình trong việc khai thác tương tác đa biến giữa các thành phần mỡ máu.
* **Giá trị thực tiễn từ nhóm đặc trưng không xâm lấn (Kịch bản C):** Các chỉ số nhân trắc học và lâm sàng đơn thuần có chứa tín hiệu phân loại (macro-F1 vượt mức cơ sở) nhưng chưa đủ mạnh để phân tách rạch ròi 5 mức LDL-C. Kết quả này khẳng định vai trò thiết yếu của xét nghiệm sinh hóa trong chẩn đoán chính xác, tránh rủi ro bỏ sót ca bệnh nếu chỉ sàng lọc bằng dữ liệu không xâm lấn.
* **Hạn chế và hướng phát triển:** Nghiên cứu hiện đánh giá trên một lần chia tập dữ liệu độc lập, số mẫu nhóm nguy cơ rất cao (*Very high*) còn hạn chế ($n = 11$) và giải thích mô hình mạng nơ-ron qua xấp xỉ KernelExplainer. Hướng tiếp theo sẽ mở rộng sang dữ liệu LDL-C đo trực tiếp (*direct assay*/*$\beta$-quantification*), tích hợp trọng số khảo sát NHANES và kiểm định chéo trên nhiều chu kỳ dữ liệu để tối ưu khả năng khái quát hóa quần thể.
