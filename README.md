# LDL-C Level Classification from Invasive and Non-Invasive Determinants

Mẫu dự án học phần **Thống kê Y sinh và Khoa học Dữ liệu (BSDS)**.

## 1. Mục tiêu dự án
- **Bài toán y sinh:** Phân loại 5 mức nồng độ LDL-C theo phân tầng NCEP ATP III (`Optimal` < 100; `Near optimal` 100–129; `Borderline high` 130–159; `High` 160–189; `Very high` ≥ 190 mg/dL) dựa trên nhóm biến xét nghiệm lipid máu (*invasive*) và nhóm biến không xâm lấn (*non-invasive*: nhân khẩu học, nhân trắc, huyết áp/mạch, lối sống, kinh tế xã hội).
- **Câu hỏi nghiên cứu chính:** Có thể phân loại chính xác 5 mức LDL-C từ biến *invasive* và *non-invasive* hay không, và nhóm biến *non-invasive* đóng góp thêm giá trị dự báo bao nhiêu khi đã có chỉ số xét nghiệm lipid?

## 2. Mô tả dữ liệu
- **Nguồn gốc:** Bộ dữ liệu khảo sát dinh dưỡng và sức khỏe quốc gia Hoa Kỳ CDC/NCHS NHANES chu kỳ 2021–2023 (các tệp `.xpt` hậu tố `_L`: `DEMO`, `BMX`, `TRIGLY`, `TCHOL`, `HDL`, `SMQ`, `PAQ`, `SLQ`, `BPXO`, và tùy chọn `BIOPRO`). Bản tham khảo cấu trúc trên Kaggle: `rasikaekanayakadevlk/ldl-cholesterol-and-lifestyle-nhanesbased-dataset`.
- **Cỡ mẫu:** Từ 3,996 người tham gia có dữ liệu trong `TRIGLY_L` (mẫu nhịn ăn buổi sáng) sau làm sạch còn **3,115 người lớn** với **61 đặc trưng** (3 biến lipid và 58 biến không lipid).
- **Biến chính & phân bố nhãn:** Biến mục tiêu `ldlc_level` được tạo từ `LBDLDL` bằng `np.digitize` theo các ngưỡng `[100, 130, 160, 190]` mg/dL:
  - Lớp 0 (`Optimal`): 1,344 mẫu (43.1%)
  - Lớp 1 (`Near optimal`): 941 mẫu (30.2%)
  - Lớp 2 (`Borderline high`): 566 mẫu (18.2%)
  - Lớp 3 (`High`): 209 mẫu (6.7%)
  - Lớp 4 (`Very high`): 55 mẫu (1.8%)
- **Giấy phép:** Dữ liệu mở công khai của NCHS/CDC (tuân thủ quy định không cố gắng tái nhận diện người tham gia). Giấy phép bản Kaggle tham khảo: `[CC0 1.0 Universal (Public Domain Dedication)](https://creativecommons.org/publicdomain/zero/1.0/)`
## 3. Quy trình làm việc

**Tổng quan:**
Dữ liệu thô (`data/raw/*.xpt`) → `notebooks/01_cleaning` → `02_eda` → `03_modeling` → `reports/`.
Các notebook gọi cùng mã nguồn trong `src/`, nên có thể chạy bằng dòng lệnh hoặc bằng notebook và cho cùng kết quả (seed 42).

**Quy trình chi tiết của nhóm:**

1. **Tiền xử lý & gán nhãn** (`src/data_audit.py`, `src/ldl_common.py`): Thu thập tệp `.xpt` → ghép bảng theo mã định danh `SEQN` → làm sạch dữ liệu (người lớn ≥ 18 tuổi, BMI 10–90, đổi mã "từ chối/không biết" thành `NaN`) → gán nhãn `ldlc_level` 5 lớp theo ATP III từ `LBDLDL` (mốc 100/130/160/190 mg/dL) → loại biến nhiễu/rò rỉ theo kiến thức miền (mọi biến LDL, trọng số khảo sát, cờ trạng thái, bản đơn vị SI trùng lặp, nhóm sinh hóa BIOPRO).

2. **Kịch bản đầu vào** (`src/ldl_common.py`): Giữ nguyên nhãn và tập mẫu, chỉ thay đổi nhóm biến lipid đưa vào mô hình.

   | Kịch bản | Đầu vào | Mục đích |
   |---|---|---|
   | A | TC + HDL + TG + biến non-invasive | Đầy đủ |
   | B | TC + HDL + biến non-invasive (bỏ TG) | Đánh giá vai trò của TG |
   | C | Chỉ biến non-invasive (bỏ toàn bộ xét nghiệm lipid) | Khả năng sàng lọc không xét nghiệm máu |

3. **Phân chia dữ liệu:** Chia tập huấn luyện/kiểm thử tỷ lệ 80/20 phân tầng (`stratified`, `seed = 42`). Chia **một lần duy nhất** trước mọi bước xử lý, nên mọi kịch bản dùng chung tập mẫu.

4. **Workflow học máy (`ImbPipeline` trong 5-fold Cross-Validation):** Lọc giá trị khuyết (`missing`, bỏ cột thiếu ≥ 40%) → chuẩn hóa (`StandardScaler`) → điền khuyết (`KNNImputer`) → lọc phương sai (`VarianceThreshold`) → lọc tương quan (`CorrelationFilter(0.85)`) → lọc đa cộng tuyến (`VIFFilter(10)`) → chọn đặc trưng (`SelectKBest(ANOVA, 15)` kết hợp `RF embedded`) → cân bằng lớp (`SMOTE`) → huấn luyện mô hình. Mọi bước lọc/chọn đặc trưng chỉ được fit trên dữ liệu huấn luyện của từng fold để tránh rò rỉ.

5. **Mô hình và baseline** (`src/run_analysis.py`, `src/run_ablation.py`):
   - Mô hình: CatBoost, TabNet, MLP.
   - Baseline so sánh: Random Forest, XGBoost, bộ phân loại đoán lớp đa số.

6. **Đánh giá:** Huấn luyện trên toàn bộ tập huấn luyện và đánh giá trên tập kiểm thử bằng các chỉ số: `Accuracy`, `Macro-F1`, `Quadratic Weighted Kappa (QWK)`, độ chính xác sai lệch tối đa 1 bậc (`Within-1 accuracy`), `AUC` one-vs-rest và `Brier`. Báo cáo kèm khoảng tin cậy 95% (bootstrap phân tầng 2,000 lần cho chỉ số tổng; Clopper–Pearson cho recall từng lớp), kiểm định McNemar chính xác có hiệu chỉnh Holm để so sánh mô hình, và hiệu năng theo giới/nhóm tuổi/chủng tộc.

7. **Kiểm tra rò rỉ nhãn & độ nhạy** (`src/leakage_checks.py`, `src/run_ablation.py --sensitivity`): Kiểm định hoán vị nhãn trên toàn bộ pipeline, pipeline cố ý rò rỉ để đối chứng, baseline công thức Friedewald, và các phân tích độ nhạy (gộp lớp, cách xử lý mất cân bằng, hồi quy rồi cắt ngưỡng, thêm/bớt khối BIOPRO và từng bước tiền xử lý).

**Thứ tự chạy bằng dòng lệnh:**

```bash
pip install -r requirements.txt
python scripts/download_data.py                  # tải .xpt vào data/raw/
python src/data_audit.py                         # kiểm toán dữ liệu
python src/run_analysis.py --scenario A          # mô hình chính 
python src/run_ablation.py                       # bảng so sánh kịch bản A/B/C/D
python src/leakage_checks.py --n-perm 1000       # kiểm tra rò rỉ nhãn
pytest -q                                        # chạy kiểm thử
```
## 4. Cài đặt và thực thi

**Môi trường:** Python `[3.12.9]`; cài thư viện bằng `pip install -r requirements.txt` và `pip install catboost pytorch-tabnet`. Seed cố định `random_state = 42`.

**Lệnh chuẩn của khung dự án:**

```bash
python run.py setup
python run.py data
python run.py analysis
python run.py check
python run.py report
```

Các lệnh trên tương ứng với các script chi tiết ở mục 3:

| Lệnh | Script tương ứng |
|---|---|
| `setup` | `pip install -r requirements.txt`, `pip install catboost pytorch-tabnet` |
| `data` | `scripts/download_data.py`, `scripts/make_checksums.py`, `src/data_audit.py` |
| `analysis` | `src/run_analysis.py`, `src/run_ablation.py` |
| `check` | `src/leakage_checks.py`, `pytest -q` |
| `report` | tổng hợp kết quả vào `reports/` |

## 5. Giới hạn của nghiên cứu

Nghiên cứu này có một số hạn chế cần lưu ý khi diễn giải kết quả và định hướng phát triển:

- **Nhãn là giá trị tính toán, không đo trực tiếp:** `LBDLDL` được tính từ TC, HDL và Triglyceride theo công thức ước lượng. Hạn chế của dataset
- **Thiên kiến chọn mẫu:** `LBDLDL` chỉ có khi TG ≤ 400 mg/dL (TG lớn nhất trong mẫu là 399 mg/dL) và chỉ có ở mẫu nhịn ăn buổi sáng, nên các ca TG rất cao bị loại và mô hình có thể kém trên nhóm này.
- **Hạn chế dự báo của nhóm biến không xâm lấn (*non-invasive*):** Các mô hình chỉ dùng biến *non-invasive* (nhân khẩu học, nhân trắc, huyết áp, lối sống) cho `Macro-F1` chéo khoảng 0.20–0.23 và accuracy kiểm thử khoảng 0.25–0.42, thấp hơn mức đoán lớp đa số (0.4318). Các biến này chưa đủ giá trị để thay thế xét nghiệm máu lâm sàng.
- **Mất cân bằng lớp nghiêm trọng:** Lớp `Very high` (≥ 190 mg/dL) chỉ có 55 mẫu trong toàn bộ dữ liệu (1.77%), tương ứng 11 mẫu trên tập kiểm thử. Khoảng tin cậy rất rộng (11/11 đúng vẫn chỉ cho khoảng tin cậy Clopper–Pearson 95% từ 0.715 đến 1.000), nên kết luận về lớp này chỉ mang tính mô tả.
- **Phương pháp luận và thiết kế mẫu:**
  - Chỉ có một lần phân chia huấn luyện/kiểm thử ngẫu nhiên tỷ lệ 80/20 trên một chu kỳ NHANES (2021–2023), chưa có tập kiểm định độc lập bên ngoài.
  - Chưa áp dụng trọng số khảo sát phức hợp của NHANES, nên kết quả chưa đại diện cho toàn bộ dân số Hoa Kỳ.
  - Kế hoạch phân tích thống kê được viết sau khi chạy mô hình nên một phần các so sánh là hậu nghiệm.
- **Khả năng ngoại suy quần thể:** Dữ liệu từ người dân Hoa Kỳ chưa được hiệu chỉnh hay kiểm chứng trên người Việt Nam hoặc các chu kỳ khác.

## Lộ trình nộp

| Mốc | Tuần | Biểu mẫu và sản phẩm của nhóm |
|---|---|---|
| **M1** | 4 | **Bản ý tưởng (`01`)**: Xác định bài toán phân loại 5 mức LDL-C từ biến *invasive* và *non-invasive*, câu hỏi nghiên cứu, lựa chọn nguồn dữ liệu NHANES 2021–2023. |
| **M2** | 8 | **Hoàn thiện (`01`, `02`, `03`, `05`, kế hoạch `04`, sàng lọc đạo đức `07` phần A)**:<br>- Hoàn tất tiền xử lý, gán nhãn `ldlc_level` và ghép các bảng `.xpt` (`DEMO`, `BMX`, `TRIGLY`, `TCHOL`, `HDL`, `SMQ`, v.v.).<br>- Xây dựng đường ống cơ sở (`ImbPipeline` với Imputer, VarianceThreshold, Correlation/VIF Filter). |
| **M3** | 12 | **Cập nhật (`04`, `05`); nháp `06`; phát hành `v0.5.0`**:<br>- Hoàn thiện quy trình huấn luyện chéo 5-fold CV, chọn đặc trưng (`SelectKBest`, `RF embedded`) và xử lý mất cân bằng dữ liệu (`SMOTE`).<br>- Chạy thực nghiệm cắt bỏ đặc trưng (ablation study) giữa các kịch bản A/B/C/D.<br>- Phát hành phiên bản mã nguồn `v0.5.0` trên GitHub. |
| **M4** | 15 | **Hoàn tất (`06`, `07` đầy đủ, `08`, khai báo AI, sổ tuyên bố); phát hành `v1.0.0`**:<br>- Hoàn chỉnh báo cáo tổng thể, phân tích kết quả trên tập kiểm thử (`Accuracy`, `Macro-F1`, `QWK`, `Within-1`).<br>- Đóng gói mã nguồn chạy qua `python run.py`, hoàn thiện checklist nộp bài và phát hành `v1.0.0`. |


## Giấy phép

- **Mã nguồn của mẫu và dự án:** Phát hành theo giấy phép MIT ([`LICENSE`](LICENSE)).
- **Biểu mẫu và tài liệu báo cáo:** Phát hành theo giấy phép Creative Commons Attribution 4.0 International — CC BY 4.0 ([`LICENSE-docs`](LICENSE-docs)).
- **Dữ liệu nghiên cứu:**
  - Bộ dữ liệu gốc NHANES 2021–2023 thuộc phạm vi công cộng do Trung tâm Thống kê Y tế Quốc gia Hoa Kỳ (NCHS/CDC) cung cấp miễn phí cho mục đích nghiên cứu khoa học, kèm điều khoản bắt buộc không được sử dụng dữ liệu để tái nhận diện danh tính người tham gia khảo sát.
  - Bộ dữ liệu tham khảo trên Kaggle (`rasikaekanayakadevlk/ldl-cholesterol-and-lifestyle-nhanesbased-dataset`): phát hành theo giấy phép [CC0 1.0 Universal (Public Domain Dedication)](https://creativecommons.org/publicdomain/zero/1.0/); dữ liệu có nguồn gốc từ NHANES.
- Chi tiết quy định bản quyền xem tại: [LICENSE_NOTES.md](LICENSE_NOTES.md).


# HMYT Project — Repo Nộp Bài Chung Của Lớp

Repo này là nơi **sinh viên môn Học Máy trong Y Tế (ET4248)** nộp bài đồ án
theo đề tài đã chọn trong [Ngân hàng đề tài](https://fossbk-spec.github.io/hmyt-book/du_an_mon_hoc).

- **Đề bài, y văn, workflow chi tiết:** xem tại
  [hmyt-book](https://fossbk-spec.github.io/hmyt-book/) — repo này **không**
  chứa lại đề bài, chỉ chứa bài làm của sinh viên.
- **Mỗi nhóm = 1 thư mục riêng** dưới `submissions/`, đặt tên theo đúng quy
  ước ở [CONTRIBUTING.md](CONTRIBUTING.md).
- **Nộp bài qua Pull Request** — không push trực tiếp vào `main`. Xem quy
  trình đầy đủ trong [CONTRIBUTING.md](CONTRIBUTING.md).

## Vì sao dùng Pull Request thay vì push trực tiếp?

1. **Cách ly giữa các nhóm** — mỗi PR chỉ được phép đổi file trong đúng 1
   thư mục `submissions/<đề-tài>_<mã-nhóm>/` của nhóm đó. CI tự động chặn
   PR nếu đụng vào thư mục của nhóm khác (xem
   `.github/workflows/validate-submission.yml`).
2. **Không mất bài** — lịch sử Git giữ nguyên toàn bộ commit của từng nhóm;
   `main` chỉ nhận bản đã qua kiểm tra tự động + giảng viên duyệt.
3. **Không nộp nhầm/nộp thiếu** — CI kiểm tra cấu trúc thư mục, file bắt
   buộc (`submission.json`, `README.md`), và chặn các mẫu hình dữ liệu
   nhạy cảm phổ biến (khóa API, thông tin bệnh nhân thật) trước khi merge.

## Kiểm tra bài nộp: 3 lớp

| Lớp | Công cụ | Vai trò |
|---|---|---|
| 1. Cổng bắt buộc | `scripts/validate_submission.py` (CI `validate-submission.yml`) | Cách ly thư mục, schema, secret, file nặng — ❌ thì không merge |
| 2. Kiểm tra theo rubric | `scripts/review_project.py` (CI `review-submission.yml`) | Đối chiếu bài nộp với [rubric 100 điểm](https://fossbk-spec.github.io/hmyt-book/du_an_mon_hoc) + yêu cầu riêng của từng đề tài: nghi vấn rò rỉ dữ liệu, độ đo, XAI, tái lập, liêm chính (PHI, trích dẫn, số liệu, sao chép) và **3 tầng phương án nâng cao chất lượng**. Tư vấn — không chặn merge, không phải điểm |
| 3. Review chuyên sâu | `.agents/workflows/kiem-tra-du-an.md` (Claude Code: `/kiem-tra-du-an`) | Giảng viên/TA (có AI hỗ trợ) xác minh kết quả tự động, chấm các mục cần con người, soạn nhận xét theo mẫu |

Sinh viên tự chạy lớp 2 trước khi nộp:

```
python scripts/review_project.py submissions/<topic_slug>_<ma_nhom>            # mốc theo submission.json
python scripts/review_project.py submissions/<topic_slug>_<ma_nhom> --milestone m2 --online
```

Giảng viên review cả lớp: `python scripts/review_project.py --all --output-dir review_reports`
hoặc chạy workflow **Review Submission (rubric)** (Actions → Run workflow, để trống `folder`).

Danh sách đề tài và trọng số các mốc trong `rubric/` được đối chiếu tự động với dữ liệu
công khai của [hmyt-book](https://fossbk-spec.github.io/hmyt-book/) (`data/projects.json`,
`data/rubric.json`) bằng `scripts/check_upstream.py` — chạy trong CI
`review-tool-selftest.yml` và hằng tuần. Xem [`rubric/README.md`](rubric/README.md).

## Cấu trúc repo

```
hmyt-project/
├── submissions/
│   ├── _TEMPLATE/                  ← Copy thư mục này để bắt đầu nộp bài
│   │   ├── submission.json         ← Thông tin nhóm + đề tài (bắt buộc)
│   │   ├── README.md               ← Tóm tắt bài làm (bắt buộc)
│   │   ├── report/                 ← Báo cáo (PDF/Markdown)
│   │   ├── src/                    ← Mã nguồn
│   │   └── slides/                 ← Slide thuyết trình (tuỳ chọn)
│   │
│   └── <topic_slug>_<ma_nhom>/     ← 1 thư mục nộp bài của 1 nhóm
│       └── ... (giống cấu trúc _TEMPLATE)
│
├── scripts/
│   ├── validate_submission.py      ← Cổng bắt buộc của CI
│   ├── review_project.py           ← Kiểm tra theo rubric + gợi ý nâng cao
│   └── tests/                      ← Test của công cụ review
├── rubric/                         ← Cấu hình rubric, hồ sơ 15 đề tài, gợi ý nâng cao
├── .github/
│   ├── workflows/validate-submission.yml
│   ├── workflows/review-submission.yml
│   ├── workflows/review-tool-selftest.yml
│   └── PULL_REQUEST_TEMPLATE.md    ← Mẫu PR + Biomedical Reproducibility Checklist
├── .agents/workflows/kiem-tra-du-an.md  ← Quy trình review chuyên sâu (GV/TA + AI)
├── AGENTS.md / CLAUDE.md           ← Chính sách cho agent AI trong repo này
├── CONTRIBUTING.md                 ← Hướng dẫn nộp bài chi tiết từng bước
└── CODEOWNERS                      ← Định tuyến review PR tới giảng viên/TA
```
