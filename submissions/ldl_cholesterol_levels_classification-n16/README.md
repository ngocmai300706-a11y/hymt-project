# Tóm tắt đề tài

- **Đề tài:** Phân loại mức LDL-Cholesterol từ các yếu tố xâm lấn (lipid máu) và không xâm lấn — đề tài tự đề xuất
- **Nhóm:** n16 (MSSV: 202414823, 202414851)
- **Mô hình so sánh (6):** mô hình tuyến tính Logistic Regression (mốc tham chiếu); mô hình cây Random Forest, XGBoost, CatBoost; mạng nơ-ron MLP, TabNet + SHAP để giải thích
- **Kết quả kịch bản A (lipid + không xâm lấn, tập test n = 623):** Logistic Regression có CV macro-F1 cao nhất 0,9695 ± 0,0129 (test: macro-F1 0,9508, accuracy 0,9791, QWK 0,9900); MLP có macro-F1 trên tập test cao nhất 0,9602 (accuracy 0,9695, QWK 0,9852; CV macro-F1 0,9157 ± 0,0308). Khác biệt giữa hai mô hình chưa có ý nghĩa thống kê (McNemar–Holm, p = 0,41)
- **Kết quả kịch bản B (như A nhưng bỏ TG):** macro-F1 trên tập test khoảng 0,77–0,81; Logistic Regression có CV macro-F1 cao nhất 0,7792 ± 0,0311 (test: macro-F1 0,8060, accuracy 0,8507, QWK 0,9269), XGBoost có macro-F1 trên tập test cao nhất 0,8099
- **Kết quả kịch bản C (chỉ biến không xâm lấn):** macro-F1 trên tập test chỉ khoảng 0,20–0,28, cho thấy các biến này có thể chưa đủ để phân loại 5 mức LDL-C
- **Lưu ý khi đọc kết quả:** LDL-C trong NHANES được tính từ TC, HDL-C và TG, nên kịch bản A được xem là cận trên
## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `report/REPORT.md` | Báo cáo rút gọn (phương pháp, kết quả, kiểm tra rò rỉ, hạn chế) + `report/figures/` |
| `slides/` | Slide thuyết trình (.pptx, bản cập nhật theo kết quả cuối) |
| `src/` | Mã nguồn tách từ notebook (xem bảng dưới) |
| `scripts/tests/test_pipeline.py` | Test chống rò rỉ nhãn và tính nhất quán dữ liệu |
| `notebooks/` | Notebook Colab gốc, còn nguyên output của lần chạy cuối |
| `results/` | Log output của từng script trong lần chạy cuối (để đối chiếu số liệu trong báo cáo/slide) |
| `data/CHECKSUMS.txt` | SHA-256 của 10 file .XPT đã dùng (dữ liệu không commit vào repo) |

| Script | Việc làm | Output |
|---|---|---|
| `src/download_data.py` | Tải 10 file NHANES `_L.xpt` từ CDC vào `data/raw/` | `data/raw/*.xpt`, `download_log.txt` |
| `src/make_checksums.py` | Tính SHA-256 các file đã tải | `data/CHECKSUMS.txt` |
| `src/ldl_common.py` | Hàm dùng chung: nạp/ghép dữ liệu, gán nhãn, pipeline, mô hình, chỉ số |  |
| `src/data_audit.py` | Kiểm kê dữ liệu, truy vết số cột, kiểm tra ngoại lai, phân bố lớp | `reports/audit/` |
| `src/run_analysis.py` | Mô hình chính (kịch bản A), CV 5-fold, bootstrap CI, McNemar + Holm | `reports/analysis/` |
| `src/run_ablation.py` | Kịch bản A/B/C/D, kiểm định H1, H2 | `reports/ablation/` |
| `src/leakage_checks.py` | Baseline Friedewald, pipeline cố ý rò rỉ, kiểm định hoán vị nhãn | `reports/leakage/` |
| `src/run_shap.py`, `src/run_shap_all_models.py` | SHAP lớp Very high cho 1 hoặc cả 5 mô hình | `reports/shap/` |

## Cách chạy lại (reproducibility)

Chạy từ thư mục `submissions/ldl_cholesterol_levels_classification-n16/`:

```bash
pip install -r requirements.txt
python src/download_data.py --out data/raw       # tải 10 file .XPT (~vài chục MB) từ CDC
python src/make_checksums.py                      # so khớp với data/CHECKSUMS.txt
python src/data_audit.py
python src/run_analysis.py                        # ~vài phút; TabNet chậm nhất
python src/run_ablation.py
python src/leakage_checks.py                      # 100 lần hoán vị nhãn
python src/run_shap.py
python src/run_shap_all_models.py                 # MLP/TabNet dùng KernelExplainer, chậm
python tests/test_pipeline.py
```
Hoặc mở `notebooks/LDL_classification_N16.ipynb` trên Google Colab và chạy tuần tự các cell.

- **Dữ liệu:** NHANES 2021– 2023, các file `DEMO_L, BMX_L, TRIGLY_L, TCHOL_L, HDL_L, SMQ_L, PAQ_L, SLQ_L, BPXO_L, BIOPRO_L` tại <https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?Cycle=2021-2023>. Dữ liệu công khai, đã khử định danh; không chứa dữ liệu bệnh nhân thật của nhóm. Thư mục `data/raw/` ( trên googlecolab) không được commit.

