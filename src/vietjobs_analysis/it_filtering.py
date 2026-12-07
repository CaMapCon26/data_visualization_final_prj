"""Auditable, conservative filtering of the dataset's IT category candidates."""

from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class TitleDecision:
    decision: str
    role_family: str
    rule_id: str
    reason: str


# Clear non-IT job functions take precedence even where they mention software/IT.
CLEAR_EXCLUSIONS: tuple[tuple[str, str], ...] = (
    (r"\b(sales?|telesales|account executive|account manager|key account|business development|presales|pre-sales|kinh doanh|bán hàng|tư vấn bán hàng)\b", "clear_non_it_sales"),
    (r"(thiết kế đồ họa|thiết kế đồ hoạ|graphic designer|graphic design|marketing designer|\bdesigner\b|\bartist\b|animation|video editor|game artist|game designer|ui\s*/\s*ux|ux\s*/\s*ui)", "clear_non_it_design"),
    (r"\b(marketing|digital marketer|nhân sự|recruiter|human resources|kế toán|accountant|tài chính|finance|pháp chế|luật sư|customer care|chăm sóc khách hàng|giáo viên|giảng viên|trợ giảng|translator|phiên dịch|tuyển sinh|admissions|nhập liệu|data entry|trợ lý giám đốc)\b", "clear_non_it_occupation"),
)

INCLUSIONS: tuple[tuple[str, str, str], ...] = (
    ("software_development", r"\b(software|web|mobile|android|ios|java|python|golang|backend|back-end|frontend|front-end|full\s*stack|fullstack|developer|programmer)\b|nhà phát triển|phụ trợ|stack đầy đủ|phát triển (phần mềm|ứng dụng|web|di động|thống nhất|góc cạnh)|lập trình|kỹ sư phần mềm", "software engineering/development title terms"),
    ("data_ai", r"\b(data|machine learning|ml engineer|ai engineer|llm engineer|data scientist|data analyst)\b|dữ liệu|khoa học dữ liệu|trí tuệ nhân tạo|học máy", "explicit data, AI, or machine-learning title terms"),
    ("qa_testing", r"\b(qa|quality assurance|tester|test lead|software test(er|ing)?)\b|kiểm thử phần mềm|chuyên viên kiểm thử|nhân viên kiểm thử|người kiểm tra (hiệu suất|tự động hóa)|người thử nghiệm", "explicit software QA/testing title terms"),
    ("it_operations", r"\b(it support|it helpdesk|helpdesk|sys\s*admin|system administrator|system engineer|network engineer|network administrator|devops|sre|cloud engineer|database administrator|dba|infrastructure engineer|cyber ?security|information security|openstack|linux system)\b|\bIT\b|\bCNTT\b|công nghệ thông tin|an ninh mạng|an ninh đám mây|bảo mật đám mây|an toàn thông tin|quản trị hệ thống|quản trị mạng|quản trị.*hệ thống|hạ tầng công nghệ thông tin|kỹ sư hệ thống|kỹ sư mạng|kỹ thuật viên IT|kỹ thuật máy tính", "explicit IT operations, support, infrastructure, network, or security title terms"),
    ("embedded_game_engineering", r"\b(embedded|firmware|unity developer|unreal developer|game developer|robotics engineer)\b|lập trình nhúng|kỹ sư nhúng|linux nhúng", "explicit embedded, firmware, or game-development title terms"),
    ("enterprise_software", r"\b(sap developer|erp developer|odoo developer|software implementation|software deployment)\b|triển khai phần mềm|vận hành phần mềm", "explicit enterprise-software development or implementation terms"),
)

AMBIGUOUS: tuple[tuple[str, str], ...] = (
    (r"\b(business analyst|business analysis|product owner|product manager|project manager|solution architect|solution consultant|presales|pre-sales|erp coordinator|technical consultant)\b|phân tích nghiệp vụ|quản lý dự án|chủ sở hữu sản phẩm|kiến trúc sư giải pháp|tư vấn giải pháp", "needs_domain_review"),
    (r"\b(design|designer|artist|marketing|sales|kinh doanh|thiết kế|tư vấn|kỹ thuật viên|nhân viên kỹ thuật|chuyên viên)\b", "generic_or_domain_ambiguous_title"),
)


def classify_title(title: object) -> TitleDecision:
    """Classify a title as include, exclude, or review; unknowns are never silently included."""
    value = "" if pd.isna(title) else str(title).strip().casefold()
    for pattern, rule in CLEAR_EXCLUSIONS:
        if re.search(pattern, value, flags=re.IGNORECASE):
            family = "sales" if "sales" in rule else "design" if "design" in rule else "other_non_it"
            return TitleDecision("exclude", family, rule, "Title explicitly identifies a non-IT occupational function.")
    for family, pattern, reason in INCLUSIONS:
        if re.search(pattern, value, flags=re.IGNORECASE):
            return TitleDecision("include", family, f"include_{family}", reason)
    for pattern, rule in AMBIGUOUS:
        if re.search(pattern, value, flags=re.IGNORECASE):
            return TitleDecision("review", "unresolved", rule, "Title alone does not establish a clearly IT technical role; manual review is required.")
    return TitleDecision("review", "unresolved", "unmatched_title", "No high-confidence IT or non-IT title rule matched.")


def build_title_mapping(
    jobs: pd.DataFrame,
    manual_overrides: dict[str, str] | None = None,
    manual_role_families: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Return one auditable title mapping row per unique observed title."""
    grouped = jobs.groupby("job_title", dropna=False).size().rename("job_count").reset_index()
    decisions = grouped["job_title"].map(classify_title)
    grouped["auto_decision"] = decisions.map(lambda d: d.decision)
    manual_overrides = manual_overrides or {}
    grouped["manual_override"] = grouped["job_title"].map(manual_overrides).fillna("")
    valid = {"include", "exclude", "review"}
    invalid = set(grouped["manual_override"]) - {""} - valid
    if invalid:
        raise ValueError(f"Unsupported manual title decisions: {sorted(invalid)}")
    grouped["decision"] = grouped.apply(lambda row: row["manual_override"] or row["auto_decision"], axis=1)
    grouped["auto_role_family"] = decisions.map(lambda d: d.role_family)
    manual_role_families = manual_role_families or {}
    grouped["manual_role_family"] = grouped["job_title"].map(manual_role_families).fillna("")
    grouped["role_family"] = grouped["manual_role_family"].where(grouped["manual_role_family"].ne(""), grouped["auto_role_family"])
    grouped["rule_id"] = decisions.map(lambda d: d.rule_id)
    grouped["reason"] = decisions.map(lambda d: d.reason)
    return grouped.sort_values(["decision", "job_count", "job_title"], ascending=[True, False, True]).reset_index(drop=True)

