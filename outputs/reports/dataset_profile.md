# VietJobs dataset profile

Retrieved: 2026-12-07 (UTC)

- Rows: **48,092**
- Fields: **18**
- Duplicate full rows: **385**
- Missing cells: **50,274**
- Files: VietJobs.csv
- Python: 3.10.11; pandas: 2.3.3
- Dataset-specific license/usage terms: **not verified yet**; the repository software license is not assumed to cover the data.

## Fields

| Field | Inferred dtype | Missing | Missing % |
|---|---:|---:|---:|
| `job_title` | object | 0 | 0.00% |
| `location` | object | 0 | 0.00% |
| `country` | object | 0 | 0.00% |
| `qualifications` | object | 370 | 0.77% |
| `technical_skills` | object | 6,437 | 13.38% |
| `soft_skills` | object | 2,641 | 5.49% |
| `languages_required` | object | 35,796 | 74.43% |
| `experience_required` | object | 0 | 0.00% |
| `salary` | object | 0 | 0.00% |
| `contract_type` | object | 0 | 0.00% |
| `working_hours` | object | 4,982 | 10.36% |
| `benefits` | object | 39 | 0.08% |
| `description` | object | 0 | 0.00% |
| `requirements_text` | object | 9 | 0.02% |
| `category` | object | 0 | 0.00% |
| `salary_min` | int64 | 0 | 0.00% |
| `salary_max` | int64 | 0 | 0.00% |
| `salary_avg` | object | 0 | 0.00% |

## Category values

| Value | Rows |
|---|---:|
| kinh_doanh_bán_hàng_chăm_sóc_khách_hàng | 8,276 |
| sản_xuất_lao_động_phổ_thông_cơ_khí | 6,407 |
| marketing_truyền_thông_quảng_cáo_nội_dung | 5,950 |
| tài_chính_kế_toán_ngân_hàng_bảo_hiểm | 5,530 |
| du_lịch_nhà_hàng_khách_sạn_dịch_vụ | 4,243 |
| thiết_kế_nghệ_thuật_giải_trí_truyền_hình_báo_chí | 3,465 |
| nhân_sự_hành_chính_pháp_chế_tư_vấn | 3,276 |
| xây_dựng_kiến_trúc_bất_động_sản | 2,811 |
| công_nghệ_thông_tin_kỹ_thuật_số | 1,906 |
| logistics_vận_tải_chuỗi_cung_ứng | 1,813 |
| kỹ_thuật_điện_điện_tử_viễn_thông | 1,236 |
| giáo_dục_đào_tạo_nghiên_cứu | 1,165 |
| y_tế_dược_chăm_sóc_sức_khỏe_công_nghệ_sinh_học | 963 |
| ngôn_ngữ_dịch_thuật | 384 |
| nhóm_nghề_khác | 345 |
| nông_nghiệp_năng_lượng_môi_trường | 322 |

## Experience values

| Value | Rows |
|---|---:|
| 1 năm | 15,372 |
| Không yêu cầu | 12,345 |
| 2 năm | 9,781 |
| 3 năm | 5,595 |
| 6 tháng | 2,258 |
| 5 năm | 1,934 |
| 4 năm | 399 |
| 3 tháng | 142 |
| 7 năm | 91 |
| 10 năm | 64 |
| 8 năm | 34 |
| 6 năm | 30 |
| 18 tháng | 19 |
| 2 tháng | 10 |
| 9 tháng | 7 |
| 30 tháng | 5 |
| 15 năm | 3 |
| 12 năm | 2 |
| 8 tháng | 1 |

## Technical-skills representation

- Parse representations: `{"column": "technical_skills", "non_missing_values": 41655, "representation_counts": {"python_literal": 41534, "missing": 6437, "json": 121}, "parseable_container_count": 41655}`
- Sample values below are raw field examples; they are not parsed or normalized.

- `['Vận hành hệ thống xử lý nước thải', 'Phân tích chất lượng nước thải']`
- `['HACCP', 'ISO 22000', 'VietGAP', 'GLOBAL GAP']`
- `['Quản lý quy trình kỹ thuật nông nghiệp', 'Chăm sóc cây trồng', 'Tưới tiêu', 'Phòng trừ sâu bệnh', 'Quản lý ngân sách']`
- `['Thành thạo MS Office', 'Sử dụng AutoCad cơ bản', 'Đọc hiểu bản vẽ']`
- `['AutoCAD', 'MS Office', 'SketchUp', 'PVSyst', 'ETAP']`

## Scope context

The category labelled `công_nghệ_thông_tin_kỹ_thuật_số` contains 1,906 raw rows; 1,903 remain after exact-row deduplication. It is treated as the candidate pool only: title screening is documented in `outputs/reports/preprocessing_scope.md` and audit tables. The raw category includes non-IT titles, so category-only filtering is not the study's inclusion rule. Of the deduplicated candidate rows, 101 have missing `technical_skills`.

An adjacent engineering/telecommunications category contains 1,236 rows and is held out from the primary IT sample because its titles mix telecom and general engineering roles. See the title review queue and scope audit for the applied decisions.

No obvious job identifier field was detected: `none`. Stable row hashes and exact-row deduplication are used for reproducibility.

Dataset-specific usage terms: No separate dataset-specific license/usage terms were verified in the dataset listing; the GitHub repository describes its code repository as MIT, which is not assumed to license the dataset.

The published dataset description reports approximately 48,092 postings. The downloaded version has 48,092 rows (difference from that approximate figure: +0); this is a comparison note, not a validation target.
