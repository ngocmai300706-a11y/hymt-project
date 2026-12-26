
### Biomedical Reproducibility Checklist

| Mục | Đạt / Chưa | Bằng chứng | Kế hoạch nếu Chưa |
|---|---|---|---|
| Dữ liệu được phép dùng; nguồn, phiên bản, link; không định danh | Đạt | NHANES 2021–2023 công khai; `src/download_data.py`; `data/CHECKSUMS.txt` | |
| Chia theo bệnh nhân + assert | Đạt | `src/run_analysis.py:209`; `tests/test_pipeline.py:181` | |
| Scaler/Imputer/chọn đặc trưng/SMOTE chỉ fit trên Train | Đạt | `src/ldl_common.py:347` (chia tập), `378–383` (ImbPipeline) | |
| Cố định random seed | Đạt | `src/ldl_common.py:48` (`RANDOM_STATE = 42`) | |
| `requirements.txt` cố định phiên bản; README có lệnh tái lập | Chưa | Lệnh ở `README.md:75`; `requirements.txt` chưa có `torch` | Thêm `torch==2.14.1` |
| Sens, Spec, F1, ROC-AUC, PR-AUC + 95% CI | Đạt | Báo cáo mục 4.1–4.2; `results/tables/A_chi_so.csv` | |
| XAI + phân tích lỗi | Đạt | Báo cáo mục 4.3–4.5; `report/figures/cfm_A.png`; `src/run_shap_cases.py` | |
| Số liệu truy vết được tới output | Chưa | Công cụ tìm thấy 593/645 số trong output | Đối chiếu 52 số còn lại |
| Trích dẫn có trong `.bib`, DOI đã xác minh | Đạt | `report/references.bib`; 14 DOI đã xác minh qua Crossref; mục 2 citekey không có trong `.bib`. Hai chuỗi này không phải trích dẫn mà là mã SHA-256 của `DEMO_L.xpt` (bắt đầu `ca4374a1`) và `SMQ_L.xpt` (bắt đầu `abbefebf`), khớp với `data/CHECKSUMS.txt`. Nguyên nhân: mẫu nhận diện tại `scripts/review_project.py:299` coi chuỗi đặt trong dấu backtick có dạng chữ, 4 chữ số, chữ là citekey, và hai mã băm tình cờ đúng dạng đó. Nhóm không sửa file Bài kiểm tra 2 vì đề yêu cầu giữ nguyên. Commit `37c059c` (thêm backtick trong báo cáo chính) không làm hết lỗi. | |
| AI Disclosure + `docs/ai_disclosure_log.md` | Chưa | Có mục AI Disclosure và file log, nhưng mục trong báo cáo còn để trống tên công cụ | Điền tên công cụ và phạm vi sử dụng |
