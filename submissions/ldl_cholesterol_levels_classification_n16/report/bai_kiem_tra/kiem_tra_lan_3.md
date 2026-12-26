# Bài kiểm tra 3 — Nhóm n16 — Phân loại 5 mức LDL-C trên NHANES 2021–2023

- MSSV: 202414823, 202414851
- Repo: https://github.com/ngocmai300706-a11y/hymt-project
- Commit được kiểm tra: `48039c3` (nhánh `submit/LDL_Cholesterol_Levels_Classification_N16`, 26/12/2026)
- Thư mục bài nộp (viết tắt `S/`): `submissions/ldl_cholesterol_levels_classification_n16/`

# Bài kiểm tra 3 — Nhóm n16 — Phân loại 5 mức LDL-C trên NHANES 2021–2023

- MSSV: 202414823, 202414851
- Repo: https://github.com/ngocmai300706-a11y/hymt-project
- Commit được kiểm tra: `48039c3` (nhánh `submit/LDL_Cholesterol_Levels_Classification_N16`, 26/12/2026)
- Thư mục bài nộp (viết tắt `S/`): `submissions/ldl_cholesterol_levels_classification_n16/`

## 1. Pipeline: chạy lại được từ đầu đến cuối không, có chịu được review không?

**Kết luận:** `bash S/run_all.sh` đã chạy trọn trên một bản clone sạch (Windows, Git Bash, khoảng 144 phút) và qua được kiểm tra tự động. Còn thiếu review của người khác.

| Tiêu chí | Mức | Bằng chứng | Việc còn thiếu |
|---|---|---|---|
| Một lệnh từ dữ liệu thô đến kết quả | Đạt | Chạy trọn `S/run_all.sh`: tải dữ liệu → kiểm toán → test → A/B/C → kiểm tra rò rỉ → learning curve → SHAP; thời gian `real 144m38s` | Commit log chạy |
| Phiên bản và seed | Đạt sau khi sửa | 11 gói ghim trong `S/requirements.txt`; Python 3.12.10; `RANDOM_STATE = 42` tại `S/src/ldl_common.py:48` | Commit `21b0b17` thêm dòng `python==3.12.10` làm `pip install` lỗi: phải bỏ, ghi phiên bản Python ở README |
| Chống rò rỉ | Đạt | Chia 80/20 tại `ldl_common.py:347`; `ImbPipeline` tại `ldl_common.py:378–383`; assert `SEQN` không giao nhau tại `run_analysis.py:209` | |
| Unit test | 8/8 | `S/tests/test_pipeline.py` chạy trong `run_all.sh` với dữ liệu thật; cell test của `code_n16.ipynb`: 8 PASS | |
| Đối chứng rò rỉ (kịch bản C, RF) | Đạt một phần | macro-F1 đúng quy trình 0,237; cố ý SMOTE trước khi chia 0,775; hoán vị nhãn 0,197 ± 0,013, p = 0,02 | Mới 100 hoán vị, cam kết ≥ 1000 |
| `validate_submission.py` | Đạt | Kết quả `[PASSED]` | |
| `review_project.py --milestone final` (offline) | 38 đạt, 3 cảnh báo, 0 chưa đạt, 6 mục chờ GV | Cảnh báo: `topic_slug` không có trong `rubric/topics/`; chưa có W&B/TensorBoard; notebook chạy không tuần tự | Restart & Run All `code_n16.ipynb`; xin GV duyệt đề tài tự đề xuất |
| Kết quả truy được về file | Đạt | Output trong `S/results/code_n16.ipynb`; bảng trích ra `S/results/tables/*.csv` (xem `tables/README.md`); hình SHAP trong `S/report/figures/` | Nên commit thêm output của `run_all.sh` |
| Notebook khớp `src/` | Một phần | Learning curve của `run_all.sh` khớp báo cáo (LR 0,989 / 0,962) | Đối chiếu thêm bảng A/B/C |
| Review của người khác | Chưa thấy | Không tìm thấy PR của nhánh nộp bài lên `fossbk-spec/hmyt-project` | Mở PR theo `.github/PULL_REQUEST_TEMPLATE.md`, dán link: [NHÓM ĐIỀN] |

## 2. Quản lý dự án: có làm đúng cam kết ở Bài kiểm tra 2 không?

| Cam kết (B4/B5 của KT2) | Phụ trách | Hạn | Thực tế | Lệch và lý do |
|---|---|---|---|---|
| QWK, ordinal MAE, recall từng lớp + CI Clopper-Pearson, bootstrap CI, AUC, Brier, calibration | 823 | M3, tuần 10 | QWK, CI, AUC, Brier, calibration có ở mục 4.1–4.2; `MAE_class` có trong `A_chi_so.csv` | **Một phần:** báo cáo chỉ nêu recall lớp Very high, chưa đủ 5 lớp; MAE chưa đưa vào báo cáo |
| Kiểm tra rò rỉ: hoán vị nhãn, pipeline cố ý rò rỉ, baseline đơn giản | 823 | M4, tuần 12 | `src/leakage_checks.py`; SMOTE rò rỉ 0,775 so với 0,237 | **Lệch:** `--n-perm 100` thay vì ≥ 1000. Lý do: [NHÓM ĐIỀN, vd thời gian chạy] |
| SMOTE trong từng fold | 851 | M3 | `ldl_common.py:378–383` | Đúng |
| Ablation mất cân bằng và tiền xử lý | 851 | M4 | Báo cáo mục 5.2; `tables/do_nhay_*.csv` | Đúng; `class_weight` chỉ báo cáo cho RF, dùng siêu tham số mặc định |
| Báo cáo chọn đặc trưng (log, lý do, độ ổn định 5 fold) | 851 | M3 | Mục 3 báo cáo; `run_analysis.py:65–87` | **Một phần:** file `feature_selection_*.csv` chưa commit |
| SHAP mô hình cuối | 823 (bảng phân vai KT2 ghi 851 làm XAI) | M4 | Mục 4.3–4.5, 6 mô hình, 3 kịch bản; `tables/shap_cases_A.csv` | Làm nhiều hơn cam kết (KT2: 5 mô hình); phân công trong KT2 không nhất quán |
| Kiểm chứng ma trận y văn | 823, 851 | M3 | 14 mục trong `references.bib`; Fazakis sửa từ n = 7.526 thành 17.730 (còn 5.268) | Hai bản đã khác nhau, nhóm cần xác nhận đã đối chiếu đủ 13 dòng với PDF: [NHÓM ĐIỀN] |
| Datasheet, checksum, FAIR, TRIPOD+AI | 823, 851 | M4 | Báo cáo mục 6; `data/CHECKSUMS.txt` (commit `e2f9899`, 26/12) | **Trễ** so với tuần 12; `data_dictionary.md` chưa commit |
| Báo cáo, slide, dọn repo, khai báo AI | 823, 851 | Tuần 15 | `report_n16.docx`, `slide_n16.pptx`, `docs/ai_disclosure_log.md` | **Một phần:** mục AI Disclosure trong báo cáo còn chỗ trống `[tên công cụ…]` |
| Temporal validation bằng NHANES 2017–03/2020 (file `P_`, `LBXTR`) | B5 | "nếu còn thời gian" | Không có trong `download_data.py` | **Không làm.** Lý do: [NHÓM ĐIỀN] |
| Xử lý lớp Very high (n = 55; 11 ở test): gộp lớp hoặc báo cáo CI | B5 | | Làm cả hai: `do_nhay_gop_lop.csv`; recall 10/11 kèm CI | Đúng |
| Rủi ro nhãn vòng tròn (`LBDLDL` tính từ TC, HDL, TG) | B5 | | Giữ nhãn; A là cận trên, C là kết luận chính | Giảm rủi ro bằng diễn giải, chưa có nguồn LDL đo trực tiếp. Mô hình cuối (Logistic Regression) vẫn chọn theo CV ở kịch bản A |
| Trọng số khảo sát (`WTSAF`) | B5 | | Không dùng khi huấn luyện; `A_chi_so.csv` có cột weighted macro-F1 | Chưa đưa vào báo cáo |

**Các chỗ lệch khác**

- KT2 (bảng TRIPOD+AI, mục 14) ghi đã đánh giá theo giới, tuổi, chủng tộc. Bản final (mục 24) ghi **chưa làm**. KT2 đã khai quá mức.
- KT2 (khoảng trống G4) ghi dùng LightGBM, nhưng bảng kết quả và bản final không có LightGBM.
- Bảng ablation B2 của KT2 gán sai tên kịch bản B và C (0,2343 là của kịch bản chỉ non-invasive).
- Từ KT1 đến final, đề tài đổi từ 3 lớp, 18 đặc trưng, 696 mẫu test sang 5 lớp ATP III, 62 đặc trưng, 623 mẫu test. Lý do: [NHÓM ĐIỀN].
- Tiến độ dồn cuối kỳ: nhiều commit nhất của thư mục bài nộp là ngày 26/12 (92, tính mọi nhánh) và 11/12 (73).

## 3. RDM: dữ liệu có được quản lý như dữ liệu nghiên cứu thật không?

**Kết luận:** đạt một phần. Nguồn, checksum và các bước biến đổi đã có. Chưa có DMP trước khi làm, chưa commit từ điển dữ liệu, checksum chưa được dùng để kiểm chứng tự động.

### 3.1. Vòng đời 7 giai đoạn (Chương 1, mục 1.1.2)

| Giai đoạn | Nhóm n16 đã làm | Bằng chứng | Thiếu |
|---|---|---|---|
| 1. Lập kế hoạch | Kịch bản A/B/C, ngưỡng ATP III | README của `S/` | Không có DMP từ đầu; README ghi kế hoạch phân tích viết sau khi chạy mô hình |
| 2. Thu thập | Dữ liệu thứ cấp: 10 file `_L.xpt` từ CDC, 29/09–03/10/2026 | `src/download_data.py` (ghi `download_log.txt`) | `download_log.txt` chưa commit |
| 3. Xử lý, làm sạch | 3.996 → 3.115 người (có `LBDLDL`, tuổi ≥ 18, BMI 10–90); mã 7/9, 777/999/7777/9999 → NaN | `ldl_common.py:287–297`; `src/data_audit.py` | |
| 4. Chuẩn hóa, tích hợp | Ghép theo `SEQN`; 136 → 62 đặc trưng | Báo cáo mục 2 | Chưa ánh xạ LOINC/SNOMED CT |
| 5. Phân tích, tái lập | 6 mô hình, seed 42, 2.000 bootstrap | `run_all.sh`, `requirements.txt` | Chưa đóng gói môi trường (Docker) |
| 6. FAIR, chia sẻ | Repo công khai, bảng kết quả CSV | `S/results/tables/` | Chưa có DOI/PID, chưa có file LICENSE cho mã trong `S/`; báo cáo còn ghi "mã sẽ công bố sau" |
| 7. Lưu trữ, hủy | Dữ liệu thô không commit, tải lại từ CDC | `download_data.py` | Chưa nêu thời hạn lưu và cách xóa bản sao trên Colab/Drive |

### 3.2. DMP

| Thành tố | Trạng thái | Nội dung của nhóm |
|---|---|---|
| Loại dữ liệu | Có (rải rác) | Bảng, 10 file XPT, 3.115 người × 62 đặc trưng, nhãn `ldlc_level` |
| Công cụ, mã nguồn | Có | `S/src/`, `requirements.txt` |
| Tiêu chuẩn | Một phần | Tên biến NHANES, đơn vị mg/dL, TRIPOD+AI, PROBAST+AI |
| Kho lưu trữ, thời hạn | Một phần | GitHub và CDC; chưa có thời hạn |
| Riêng tư, đạo đức | Có | Dữ liệu công khai đã khử định danh, chỉ giữ `SEQN`; không tái định danh |
| Giám sát thực thi | Chưa | Chưa phân công người kiểm checksum, từ điển, phiên bản |

DMP của nhóm: `S/docs/DMP.md`, soạn hồi cứu ngày 26/12/2026. Đây **không phải** kế hoạch có trước khi thu thập dữ liệu.

### 3.3. Từ điển dữ liệu

| Hạng mục | Trạng thái | Bằng chứng | Kế hoạch |
|---|---|---|---|
| Script sinh từ điển | Có | `data_audit.py` → `reports/audit/data_dictionary_draft.csv` → `make_data_dictionary.py` | |
| File `data/data_dictionary.md` | **Chưa commit** | `run_all.sh` sinh ra file này, nhưng `S/data/` trên repo chỉ có `CHECKSUMS.txt` | Commit file đã sinh |
| Đủ nghĩa biến | Cần kiểm | Mẫu bảng có mô tả, kiểu, % thiếu, min, max | Bổ sung đơn vị, bảng mã (vd `RIAGENDR`), file nguồn, và nhãn `LBDLDL` → `ldlc_level` |

### 3.4. Truy vết nguồn gốc

| Chặng | Đầu vào → đầu ra | Nơi thực hiện |
|---|---|---|
| Tải | URL CDC chu kỳ 2021 → `data/raw/*.xpt` | `download_data.py` |
| Định danh phiên bản | 10 mã SHA-256 | `data/CHECKSUMS.txt` |
| Ghép và lọc | 3.996 × 136 → 3.115 | `ldl_common.py` (`load_merged`, `build_dataset`) |
| Chọn cột | 136 → 64 → 57 → 61 → 62 | `column_trace.csv` (sinh bởi `data_audit.py`, chưa commit) |
| Gán nhãn | `LBDLDL` → 5 lớp: 1.344 / 941 / 566 / 209 / 55 | `label_from_ldl` |
| Chia tập | 2.492 train / 623 test, seed 42 | `ldl_common.py:347` |
| Kết quả | Bảng CSV → báo cáo | `results/code_n16.ipynb` → `results/tables/` |

**Lỗ hổng cần sửa:** `run_all.sh` chạy `make_checksums.py`, script này **ghi đè** `CHECKSUMS.txt` chứ không so sánh. Sau khi chạy phải xem `git diff data/CHECKSUMS.txt`, hoặc thay bước đó bằng `(cd data/raw && sha256sum -c ../CHECKSUMS.txt)`. File checksum được commit ngày 26/12 (`e2f9899`), muộn hơn đợt tải dữ liệu ghi trong báo cáo.

---

## Biomedical Reproducibility Checklist


| Mục | Đạt / Chưa | Bằng chứng | Kế hoạch nếu Chưa |
|---|---|---|---|
| Dữ liệu được phép dùng; nguồn, phiên bản, link; không định danh | Đạt | NHANES 2021–2023 công khai; `src/download_data.py`; `data/CHECKSUMS.txt` | |
| Chia theo bệnh nhân + assert | Đạt | `src/run_analysis.py:209`; `tests/test_pipeline.py:181` | |
| Scaler/Imputer/chọn đặc trưng/SMOTE chỉ fit trên Train | Đạt | `src/ldl_common.py:347` (chia tập), `378–383` (ImbPipeline) | |
| Cố định random seed | Đạt | `src/ldl_common.py:48` (`RANDOM_STATE = 42`) | |
| `requirements.txt` cố định phiên bản; README có lệnh tái lập | Đạt | Lệnh ở `README.md:75`; `requirements.txt` |  |
| Sens, Spec, F1, ROC-AUC, PR-AUC + 95% CI | Đạt | Báo cáo mục 4.1–4.2 | |
| XAI + phân tích lỗi | Đạt | Báo cáo mục 4.3–4.5 | |
| Số liệu truy vết được tới output | Đạt với báo cáo hiện tại | Công cụ khớp 593/645 số. 52 số còn lại gồm: số đếm dùng dấu chấm hàng nghìn, số âm trong bảng hiệu chuẩn, và số cũ trong `kiem_tra_lan_2.md` | |
| Trích dẫn có trong `.bib`, DOI đã xác minh | Đạt | `report/references.bib`; 14 DOI đã xác minh qua Crossref; mục 2 citekey không có trong `.bib`. Hai chuỗi này không phải trích dẫn mà là mã SHA-256 của `DEMO_L.xpt` (bắt đầu `ca4374a1`) và `SMQ_L.xpt` (bắt đầu `abbefebf`), khớp với `data/CHECKSUMS.txt`. Nguyên nhân: mẫu nhận diện tại `scripts/review_project.py:299` coi chuỗi đặt trong dấu backtick có dạng chữ, 4 chữ số, chữ là citekey, và hai mã băm tình cờ đúng dạng đó. Nhóm không sửa file Bài kiểm tra 2 vì đề yêu cầu giữ nguyên. Commit `37c059c` (thêm backtick trong báo cáo chính) không làm hết lỗi. | |
| AI Disclosure + `docs/ai_disclosure_log.md` | Đạt | Có mục AI Disclosure và file log | |


## Biomedical Reproducibility Checklist


| Mục | Đạt / Chưa | Bằng chứng | Kế hoạch nếu Chưa |
|---|---|---|---|
| Dữ liệu được phép dùng; nguồn, phiên bản, link; không định danh | Đạt | NHANES 2021–2023 công khai; `src/download_data.py`; `data/CHECKSUMS.txt` | |
| Chia theo bệnh nhân + assert | Đạt | `src/run_analysis.py:209`; `tests/test_pipeline.py:181` | |
| Scaler/Imputer/chọn đặc trưng/SMOTE chỉ fit trên Train | Đạt | `src/ldl_common.py:347` (chia tập), `378–383` (ImbPipeline) | |
| Cố định random seed | Đạt | `src/ldl_common.py:48` (`RANDOM_STATE = 42`) | |
| `requirements.txt` cố định phiên bản; README có lệnh tái lập | Đạt | Lệnh ở `README.md:75`; `requirements.txt` |  |
| Sens, Spec, F1, ROC-AUC, PR-AUC + 95% CI | Đạt | Báo cáo mục 4.1–4.2 | |
| XAI + phân tích lỗi | Đạt | Báo cáo mục 4.3–4.5 | |
| Số liệu truy vết được tới output | Đạt với báo cáo hiện tại | Công cụ khớp 593/645 số. 52 số còn lại gồm: số đếm dùng dấu chấm hàng nghìn, số âm trong bảng hiệu chuẩn, và số cũ trong `kiem_tra_lan_2.md` | |
| Trích dẫn có trong `.bib`, DOI đã xác minh | Đạt | `report/references.bib`; 14 DOI đã xác minh qua Crossref; mục 2 citekey không có trong `.bib`. Hai chuỗi này không phải trích dẫn mà là mã SHA-256 của `DEMO_L.xpt` (bắt đầu `ca4374a1`) và `SMQ_L.xpt` (bắt đầu `abbefebf`), khớp với `data/CHECKSUMS.txt`. Nguyên nhân: mẫu nhận diện tại `scripts/review_project.py:299` coi chuỗi đặt trong dấu backtick có dạng chữ, 4 chữ số, chữ là citekey, và hai mã băm tình cờ đúng dạng đó. Nhóm không sửa file Bài kiểm tra 2 vì đề yêu cầu giữ nguyên. Commit `37c059c` (thêm backtick trong báo cáo chính) không làm hết lỗi. | |
| AI Disclosure + `docs/ai_disclosure_log.md` | Đạt | Có mục AI Disclosure và file log | |
### Biomedical Reproducibility Checklist

| Mục | Đạt / Chưa | Bằng chứng | Kế hoạch nếu Chưa |
|---|---|---|---|
| Dữ liệu được phép dùng; nguồn, phiên bản, link; không định danh | Đạt | NHANES 2021–2023 công khai; `src/download_data.py`; `data/CHECKSUMS.txt` | |
| Chia theo bệnh nhân + assert | Đạt | `src/run_analysis.py:209`; `tests/test_pipeline.py:181` | |
| Scaler/Imputer/chọn đặc trưng/SMOTE chỉ fit trên Train | Đạt | `src/ldl_common.py:347` (chia tập), `378–383` (ImbPipeline) | |
| Cố định random seed | Đạt | `src/ldl_common.py:48` (`RANDOM_STATE = 42`) | |
| `requirements.txt` cố định phiên bản; README có lệnh tái lập | Đạt | Lệnh ở `README.md:75`; `requirements.txt` |  |
| Sens, Spec, F1, ROC-AUC, PR-AUC + 95% CI | Đạt | Báo cáo mục 4.1–4.2 | |
| XAI + phân tích lỗi | Đạt | Báo cáo mục 4.3–4.5 | |
| Số liệu truy vết được tới output | Đạt với báo cáo hiện tại | Công cụ khớp 593/645 số. 52 số còn lại gồm: số đếm dùng dấu chấm hàng nghìn, số âm trong bảng hiệu chuẩn, và số cũ trong `kiem_tra_lan_2.md` | |
| Trích dẫn có trong `.bib`, DOI đã xác minh | Đạt | `report/references.bib`; 14 DOI đã xác minh qua Crossref; mục 2 citekey không có trong `.bib`. Hai chuỗi này không phải trích dẫn mà là mã SHA-256 của `DEMO_L.xpt` (bắt đầu `ca4374a1`) và `SMQ_L.xpt` (bắt đầu `abbefebf`), khớp với `data/CHECKSUMS.txt`. Nguyên nhân: mẫu nhận diện tại `scripts/review_project.py:299` coi chuỗi đặt trong dấu backtick có dạng chữ, 4 chữ số, chữ là citekey, và hai mã băm tình cờ đúng dạng đó. Nhóm không sửa file Bài kiểm tra 2 vì đề yêu cầu giữ nguyên. Commit `37c059c` (thêm backtick trong báo cáo chính) không làm hết lỗi. | |
| AI Disclosure + `docs/ai_disclosure_log.md` | Đạt | Có mục AI Disclosure và file log | |
