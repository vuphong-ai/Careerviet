#!/usr/bin/env python3
"""
CareerViet SEO Scope Management System — Real-time Google Sheets Sync & Master Excel Builder.

Pulls live data from:
  1. Main Project Workbook: 1kB8vIGUPpkjsE7Cy1WlebFceQMlOSodHUSezYWyeeXY
     - 2. KPI (14 contract material items + 2 KPI commitments)
     - 2.1 RUNRATE THÁNG (12-month PV & Apply run-rate, YoY, breakdown)
     - TRACKING SL CÔNG VIỆC CAM KẾT (deliverable tracking)
     - 3.3 OKRs Quý III (Q3 objectives & KRs)
     - 4. PLAN THÁNG (T1–T8 monthly execution plan)
  2. Technical Priority Checklist: 1QDzC1j31eB4XRIPGDtFLKe_rCVBAgMGiX5NX-F8Q51M
     - Checklist ưu tiên (20 technical issues P0/P1/P2 + GTV QA results)

Outputs:
  - data/scope-data.json
  - data/scope-data.js
  - CRV_Master-Scope-Control_v1.xlsx (5 standardized tabs with live formulas & dropdowns)
"""

from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

MAIN_SHEET_ID = "1kB8vIGUPpkjsE7Cy1WlebFceQMlOSodHUSezYWyeeXY"
TECH_SHEET_ID = "1QDzC1j31eB4XRIPGDtFLKe_rCVBAgMGiX5NX-F8Q51M"

TODAY = datetime.date.today()

# Month mapping for 12-month project (T1 = May 2026 .. T12 = Apr 2027)
MONTH_META = [
    {"code": "T1", "label": "T5/2026", "year": 2026, "month": 5},
    {"code": "T2", "label": "T6/2026", "year": 2026, "month": 6},
    {"code": "T3", "label": "T7/2026", "year": 2026, "month": 7},
    {"code": "T4", "label": "T8/2026", "year": 2026, "month": 8},
    {"code": "T5", "label": "T9/2026", "year": 2026, "month": 9},
    {"code": "T6", "label": "T10/2026", "year": 2026, "month": 10},
    {"code": "T7", "label": "T11/2026", "year": 2026, "month": 11},
    {"code": "T8", "label": "T12/2026", "year": 2026, "month": 12},
    {"code": "T9", "label": "T1/2027", "year": 2027, "month": 1},
    {"code": "T10", "label": "T2/2027", "year": 2027, "month": 2},
    {"code": "T11", "label": "T3/2027", "year": 2027, "month": 3},
    {"code": "T12", "label": "T4/2027", "year": 2027, "month": 4},
]


def run_gsheets_read(spreadsheet_id: str, cell_range: str) -> list[list[str]]:
    cmd = ["gsheets", "readonly", "read", spreadsheet_id, cell_range, "--json"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            f"gsheets read failed for {spreadsheet_id} {cell_range}: {proc.stderr.strip() or proc.stdout.strip()}"
        )
    text = proc.stdout.strip()
    if not text:
        return []
    return json.loads(text)


def parse_number(val: Any) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s in {"-", "–", "—", "N/A", "#DIV/0!", "#VALUE!", "#REF!"}:
        return None
    is_pct = s.endswith("%")
    s_clean = s.replace("%", "").replace("đ", "").replace("VND", "").strip()
    # Handle Vietnamese thousands separator (dots) vs English commas
    if "," in s_clean and "." in s_clean:
        # e.g. 1,234.56 or 1.234,56
        if s_clean.rfind(",") > s_clean.rfind("."):
            s_clean = s_clean.replace(".", "").replace(",", ".")
        else:
            s_clean = s_clean.replace(",", "")
    elif "." in s_clean:
        parts = s_clean.split(".")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and not is_pct):
            s_clean = s_clean.replace(".", "")
    elif "," in s_clean:
        parts = s_clean.split(",")
        if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and not is_pct):
            s_clean = s_clean.replace(",", "")
        else:
            s_clean = s_clean.replace(",", ".")
    try:
        num = float(s_clean)
        return num
    except ValueError:
        return None


def parse_int(val: Any) -> int | None:
    n = parse_number(val)
    return int(round(n)) if n is not None else None


def parse_ddmm_date(val: str) -> str | None:
    if not val:
        return None
    s = str(val).strip()
    # Match dd/mm/yyyy or dd/mm
    m = re.search(r"(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?", s)
    if not m:
        return None
    day = int(m.group(1))
    month = int(m.group(2))
    year_str = m.group(3)
    if year_str:
        year = int(year_str)
        if year < 100:
            year += 2000
    else:
        # Project spans May 2026 – Apr 2027
        year = 2026 if month >= 5 else 2027
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


def cell(row: list[str], idx: int) -> str:
    if idx < len(row) and row[idx] is not None:
        return str(row[idx]).strip()
    return ""


def parse_runrate(rows: list[list[str]]) -> dict[str, Any]:
    pv_target = [None] * 12
    pv_actual = [None] * 12
    pv_yoy = [None] * 12
    pv_jl = [None] * 12
    pv_jd = [None] * 12
    pv_tool = [None] * 12
    pv_blog = [None] * 12

    ap_target = [None] * 12
    ap_actual = [None] * 12
    ap_yoy = [None] * 12

    section = None
    for row in rows:
        label = cell(row, 0)
        low = label.lower()
        if "organic pageview" in low:
            section = "pv"
            continue
        if "apply cv" in low:
            section = "apply"
            continue
        if "tỷ lệ chuyển đổi" in low or "cách dùng" in low:
            section = "cr"
            continue

        if section == "pv":
            if low.startswith("kpi"):
                pv_target = [parse_int(cell(row, i + 1)) for i in range(12)]
            elif low.startswith("thực tế"):
                pv_actual = [parse_int(cell(row, i + 1)) for i in range(12)]
            elif low.startswith("job listing"):
                pv_jl = [parse_int(cell(row, i + 1)) for i in range(12)]
            elif low.startswith("job detail"):
                pv_jd = [parse_int(cell(row, i + 1)) for i in range(12)]
            elif low.startswith("tool"):
                pv_tool = [parse_int(cell(row, i + 1)) for i in range(12)]
            elif low.startswith("blog"):
                pv_blog = [parse_int(cell(row, i + 1)) for i in range(12)]
            elif low.startswith("yoy"):
                pv_yoy = [parse_int(cell(row, i + 1)) for i in range(12)]
        elif section == "apply":
            if low.startswith("kpi"):
                ap_target = [parse_int(cell(row, i + 1)) for i in range(12)]
            elif low.startswith("thực tế"):
                ap_actual = [parse_int(cell(row, i + 1)) for i in range(12)]
            elif low.startswith("yoy"):
                ap_yoy = [parse_int(cell(row, i + 1)) for i in range(12)]

    months = []
    pv_cum_target = 0
    pv_cum_actual = 0
    ap_cum_target = 0
    ap_cum_actual = 0
    months_reported = 0

    for i, meta in enumerate(MONTH_META):
        pt = pv_target[i] or 0
        pa = pv_actual[i]
        py = pv_yoy[i] or 0
        at = ap_target[i] or 0
        aa = ap_actual[i]
        ay = ap_yoy[i] or 0

        if pa is not None:
            months_reported += 1
            pv_cum_target += pt
            pv_cum_actual += pa
        if aa is not None:
            ap_cum_target += at
            ap_cum_actual += aa

        pv_pct = round((pa / pt) * 100, 1) if (pa is not None and pt) else None
        ap_pct = round((aa / at) * 100, 1) if (aa is not None and at) else None
        pv_yoy_pct = round(((pa - py) / py) * 100, 1) if (pa is not None and py) else None
        ap_yoy_pct = round(((aa - ay) / ay) * 100, 1) if (aa is not None and ay) else None
        cr_pct = round((aa / pa) * 100, 2) if (pa and aa is not None) else None

        months.append({
            "code": meta["code"],
            "label": meta["label"],
            "pv_target": pt,
            "pv_actual": pa,
            "pv_yoy": py,
            "pv_pct": pv_pct,
            "pv_yoy_pct": pv_yoy_pct,
            "pv_jl": pv_jl[i],
            "pv_jd": pv_jd[i],
            "pv_tool": pv_tool[i],
            "pv_blog": pv_blog[i],
            "apply_target": at,
            "apply_actual": aa,
            "apply_yoy": ay,
            "apply_pct": ap_pct,
            "apply_yoy_pct": ap_yoy_pct,
            "cr_pct": cr_pct,
        })

    pv_total_sheet = sum(m["pv_target"] for m in months)
    ap_total_sheet = sum(m["apply_target"] for m in months)
    pv_total_contract = 85_007_480
    ap_total_contract = 1_105_738

    return {
        "months_reported": months_reported,
        "time_runrate_pct": round((months_reported / 12) * 100, 1),
        "pv": {
            "sheet_annual_target": pv_total_sheet,
            "contract_annual_target": pv_total_contract,
            "discrepancy": pv_total_contract - pv_total_sheet,
            "cum_target": pv_cum_target,
            "cum_actual": pv_cum_actual,
            "cum_runrate_pct": round((pv_cum_actual / pv_cum_target) * 100, 1) if pv_cum_target else 0,
            "annual_progress_sheet_pct": round((pv_cum_actual / pv_total_sheet) * 100, 1) if pv_total_sheet else 0,
            "annual_progress_contract_pct": round((pv_cum_actual / pv_total_contract) * 100, 1) if pv_total_contract else 0,
            "remaining_sheet": max(0, pv_total_sheet - pv_cum_actual),
            "remaining_contract": max(0, pv_total_contract - pv_cum_actual),
        },
        "apply": {
            "sheet_annual_target": ap_total_sheet,
            "contract_annual_target": ap_total_contract,
            "discrepancy": ap_total_contract - ap_total_sheet,
            "cum_target": ap_cum_target,
            "cum_actual": ap_cum_actual,
            "cum_runrate_pct": round((ap_cum_actual / ap_cum_target) * 100, 1) if ap_cum_target else 0,
            "annual_progress_sheet_pct": round((ap_cum_actual / ap_total_sheet) * 100, 1) if ap_total_sheet else 0,
            "annual_progress_contract_pct": round((ap_cum_actual / ap_total_contract) * 100, 1) if ap_total_contract else 0,
            "remaining_sheet": max(0, ap_total_sheet - ap_cum_actual),
            "remaining_contract": max(0, ap_total_contract - ap_cum_actual),
        },
        "months": months,
    }


def parse_tracking_sl(rows: list[list[str]]) -> dict[str, dict[str, Any]]:
    out = {
        "content_actual": 0,
        "content_last_month": "T6 (10/2026)",
        "onpage_actual": 0,
        "onpage_last_month": "T6 (10/2026)",
        "backlink_actual": 0,
        "rd_actual": 0,
    }
    for row in rows:
        label = cell(row, 0).lower()
        val = parse_int(cell(row, 2))
        if "bài viết triển khai thực tế" in label and val is not None:
            out["content_actual"] = val
        elif "onpage urls seo thực tế" in label and val is not None:
            out["onpage_actual"] = val
        elif "sl backlink thực tế" in label and val is not None:
            out["backlink_actual"] = val
        elif "sl referal domain thực tế" in label and val is not None:
            out["rd_actual"] = val
    return out


def build_scope_ledger(kpi_rows: list[list[str]], tracking_sl: dict[str, Any]) -> list[dict[str, Any]]:
    """Build the 14 contract material items (M01–M14) + Extra/CR items."""
    # Extract exact totals from 2. KPI Bảng nguyên liệu, while keeping stable IDs & normalized delivery status
    parsed_materials: list[dict[str, Any]] = []
    in_materials = False
    for row in kpi_rows:
        row_text = " ".join(c for c in row if c)
        if "BẢNG NGUYÊN LIỆU" in row_text:
            in_materials = True
            continue
        if "Tổng (Chưa bao gồm VAT)" in row_text:
            if in_materials:
                in_materials = False
            continue
        if not in_materials:
            continue
        # Rows in BẢNG NGUYÊN LIỆU have col 3 = Hạng mục, col 4 = Diễn giải, col 5 = ĐVT, col 6 = SL, col 7 = Đơn giá, col 8 = Thành tiền
        item_name = cell(row, 3)
        desc = cell(row, 4)
        unit = cell(row, 5)
        qty = parse_int(cell(row, 6))
        total_vnd = parse_int(cell(row, 8))
        if item_name == "Hạng mục" or (not desc and not item_name):
            continue
        if not item_name and desc:
            item_name = "Lên OKRs định kỳ mỗi quý"
        if qty is None or total_vnd is None:
            continue
        unit_price = int(round(total_vnd / qty)) if qty else total_vnd
        parsed_materials.append({
            "name": item_name,
            "desc": desc,
            "unit": unit,
            "qty_committed": qty,
            "unit_price_vnd": unit_price,
            "total_vnd": total_vnd,
        })

    # Map real delivery progress onto M01..M14
    content_act = tracking_sl.get("content_actual", 416)
    onpage_act = tracking_sl.get("onpage_actual", 395)
    backlink_act = tracking_sl.get("backlink_actual", 20)
    rd_act = tracking_sl.get("rd_actual", 0)

    # Split content_act across M08 (350 edit) & M09 (200 new) proportionally based on tracking (sheet tracks combined 550)
    m08_actual = min(350, round(content_act * (350 / 550)))
    m09_actual = max(0, content_act - m08_actual)

    # Metadata enrichment by index (14 items from 2. KPI)
    enrichment = [
        ("M01", "Strategy", 1, 1, "Hoàn thành", "Đã bàn giao T1 (05/2026) — Chiến lược PV & Apply + phân tích TopCV/Seek"),
        ("M02", "Strategy", 3, 2, "Đang triển khai", "Đã lập OKR Q1, Q2, Q3 (T11/2026–T1/2027); còn OKR Q4 (cuối T9)"),
        ("M03", "Audit", 1, 1, "Hoàn thành", "Đã bàn giao Audit Technical & Cấu trúc 12/06; đang chạy đợt xử lý 20 lỗi T11–T12"),
        ("M04", "UX/UI", 1, 1, "Đang triển khai", "Đã gửi Figma JL/JD/Home/Hub/CV; đang chờ CRV golive 5 template JD, Hub & Tạo CV"),
        ("M05", "Audit", 1, 1, "Hoàn thành", "Đã hoàn thiện Audit Content, Entity Onsite (About Us) & Backlink T8"),
        ("M06", "Audit", 2, 1, "Đang triển khai", "Đã thực hiện Audit định kỳ Q1 & Q2 (T10–T11); còn 1 đợt T8–T10 + AI Visibility"),
        ("M07", "Strategy", 1, 1, "Hoàn thành", "CRV duyệt Content Strategy 27/07 (tập trung cụm Việc làm + Tool, bỏ blog lifestyle)"),
        ("M08", "Content", m08_actual, m08_actual, "Đang triển khai", f"Tổng Content thực tế trên sheet Tracking = {content_act}/550 (dừng update sau T6; đang chạy thêm 180 bài audit T12)"),
        ("M09", "Content", m09_actual, m09_actual, "Đang triển khai", "Gộp chung tracking 550 bài với M08; cần bổ sung số thực tế T7–T8 vào bảng Tracking SL"),
        ("M10", "Onpage", onpage_act, onpage_act, "Đang triển khai", f"Sheet Tracking ghi {onpage_act}/550 URL (dừng update sau T6; T12 có thêm 180 URL JL + 20 Blog)"),
        ("M11", "Offpage", 10, 10, "Hoàn thành", "Bài viết Semantic Content đi kèm chiến dịch PR/Off-page (T8–T10)"),
        ("M12", "Offpage", backlink_act, backlink_act, "Hoàn thành", f"Đã hoàn thành {backlink_act}/20 bài PR/Contextual Link DR>50 (24h, Tiền Phong, Techz...)"),
        ("M13", "Offpage", 1, 0, "Đang triển khai", "Đã triển khai Textlink Home/CM/Sidebar T10; tạm dừng chờ P0 golive & Core Update ổn định (T12 mở lại ~2.400 link/tháng)"),
        ("M14", "Offpage", rd_act, 0, "Chậm / Thiếu tracking", "Cam kết +1.000 Unique RD (5.500→6.500 trên Ahrefs), nhưng Tracking SL đang ghi 0; Plan DR T12 chưa bắt đầu"),
    ]

    ledger = []
    for idx, m in enumerate(parsed_materials):
        code, cat, actual, signed, status, note = enrichment[idx] if idx < len(enrichment) else (
            f"M{idx+1:02d}", "Other", 0, 0, "Đang triển khai", ""
        )
        pct = round((actual / m["qty_committed"]) * 100, 1) if m["qty_committed"] else 0.0
        ledger.append({
            "code": code,
            "scope_type": "In-Scope (HĐ)",
            "category": cat,
            "name": m["name"],
            "desc": m["desc"],
            "unit": m["unit"],
            "qty_committed": m["qty_committed"],
            "qty_actual": actual,
            "qty_signed": signed,
            "pct_complete": min(100.0, pct),
            "remaining": max(0, m["qty_committed"] - actual),
            "unit_price_vnd": m["unit_price_vnd"],
            "total_vnd": m["total_vnd"],
            "status": status,
            "note": note,
        })

    # Extra / Out-of-Scope items currently being executed in Plan Tháng & OKR Q3 (not explicitly priced as standalone lines)
    extras = [
        {
            "code": "EX01",
            "scope_type": "Extra / Vượt cam kết",
            "category": "Offpage",
            "name": "Hệ thống Website vệ tinh (Parasite) + Kết nối API Job",
            "desc": "Xây dựng 5 site cụm Location + 4 site cụm Title, kết nối API job từ CareerViet, viết 10 bài/site và trỏ backlink về moneysite.",
            "unit": "Website",
            "qty_committed": 0,
            "qty_actual": 5,
            "qty_signed": 0,
            "pct_complete": 55.6,
            "remaining": 4,
            "unit_price_vnd": 0,
            "total_vnd": 0,
            "status": "Đang triển khai",
            "note": "Ngoài bảng nguyên liệu gốc — cần ghi nhận thành giá trị gia tăng / đề xuất CR nếu mở rộng thêm",
        },
        {
            "code": "EX02",
            "scope_type": "Extra / Vượt cam kết",
            "category": "Offpage",
            "name": "Social Stack & Entity Offsite mở rộng (450+ Social Profile)",
            "desc": "Tạo lập 200 profile T8 + 200 profile T10–T11 + 50 profile T12, submit index mục tiêu >50% (T11 đạt 40%).",
            "unit": "Profile",
            "qty_committed": 0,
            "qty_actual": 368,
            "qty_signed": 0,
            "pct_complete": 81.8,
            "remaining": 82,
            "unit_price_vnd": 0,
            "total_vnd": 0,
            "status": "Đang triển khai",
            "note": "Hỗ trợ M14 (RD) & Entity thương hiệu; nên gom nghiệm thu chung đợt Entity",
        },
        {
            "code": "EX03",
            "scope_type": "Extra / Vượt cam kết",
            "category": "Offpage",
            "name": "3 bộ Google Entity Stacking (GGS) cho Hub / Tool / CV Hay",
            "desc": "Tăng trust trực tiếp cho 3 cụm trang chiến lược: Tất cả việc làm, Tính lương Gross-Net, CV Hay.",
            "unit": "Bộ GGS",
            "qty_committed": 0,
            "qty_actual": 0,
            "qty_signed": 0,
            "pct_complete": 0.0,
            "remaining": 3,
            "unit_price_vnd": 0,
            "total_vnd": 0,
            "status": "Chưa bắt đầu",
            "note": "Dời từ T10 sang T12 (hạn 18/12)",
        },
        {
            "code": "EX04",
            "scope_type": "Extra / Vượt cam kết",
            "category": "CRO / Widget",
            "name": "Contextual Bridge Widget Job (Blog → JL/JD) & Audit 180 URL bổ sung T12",
            "desc": "Setup widget job + tracking UTM trên 250–500 bài blog; cộng thêm đợt audit lần 2 cho 180 URL JL rớt click T12 (vượt tổng 550 bài nếu cộng dồn).",
            "unit": "Chiến dịch",
            "qty_committed": 0,
            "qty_actual": 1,
            "qty_signed": 0,
            "pct_complete": 50.0,
            "remaining": 1,
            "unit_price_vnd": 0,
            "total_vnd": 0,
            "status": "Đang triển khai",
            "note": "Cần kiểm soát trần 550 bài của M08+M09; nếu vượt 550 bài phải chốt rõ nguồn lực/CR",
        },
    ]

    return ledger + extras


def infer_contract_code(hang_muc: str, desc: str) -> str:
    txt = f"{hang_muc} {desc}".lower()
    if "vệ tinh" in txt or "parasite" in txt:
        return "EX01"
    if "social" in txt or "forum" in txt or "web 2.0" in txt:
        return "EX02"
    if "ggs" in txt:
        return "EX03"
    if "widget" in txt or "contextual bridge" in txt:
        return "EX04"
    if "plan dr" in txt or "ref" in txt or "rd " in txt:
        return "M14"
    if "textlink" in txt:
        return "M13"
    if "backlink pr" in txt or "báo pr" in txt or "contextual link" in txt:
        return "M12"
    if "ux/ui" in txt or "wireframe" in txt or "hub" in txt or "tạo cv" in txt or "form đăng tin" in txt or "ứng tuyển thành công" in txt:
        return "M04"
    if "technical" in txt or "robots" in txt or "sitemap" in txt or "schema" in txt or "google jobs" in txt or "ngành nghề" in txt or "menu" in txt or "việc làm liên quan" in txt or "h1" in txt:
        return "M03"
    if "onpage" in txt or "đăng tải" in txt or "internal link" in txt or "dynamic" in txt:
        return "M10"
    if "audit content" in txt or "refresh" in txt:
        return "M08"
    if "content" in txt or "bài" in txt or "blog" in txt:
        return "M09"
    if "chiến lược" in txt or "phân tích" in txt or "keyword" in txt:
        return "M01"
    if "okr" in txt:
        return "M02"
    return "M06"


def normalize_owner_team(pic: str, support: str) -> str:
    p = pic.lower()
    if "crv" in p or "khách" in p:
        return "CRV"
    if "crv" in support.lower():
        return "GTV + CRV"
    return "GTV"


def normalize_status(raw: str) -> str:
    s = raw.strip().lower()
    if not s:
        return "Chưa cập nhật"
    if "done" in s or "hoàn thành" in s:
        return "Done / Verified"
    if "chậm" in s:
        return "Chậm"
    if "đang làm" in s or "in progress" in s:
        return "Đang làm"
    if "chưa bắt đầu" in s or "not start" in s:
        return "Chưa bắt đầu"
    if "tiếp tục" in s:
        return "Dời tháng sau"
    if "tạm ngưng" in s or "pending" in s:
        return "Tạm ngưng"
    return raw.strip()


def normalize_priority(raw: str, desc: str) -> str:
    s = raw.strip().upper()
    if s in {"0", "1", "P0"} or "p0" in desc.lower():
        return "P0"
    if s in {"2", "3", "4", "P1"} or "p1" in desc.lower():
        return "P1"
    return "P2"


def parse_master_plan(rows: list[list[str]]) -> list[dict[str, Any]]:
    tasks = []
    cur_month_code = "T1"
    cur_month_label = "T1 (05/2026)"
    cur_okr = ""
    cur_category = ""
    seq = 0

    for row in rows:
        joined = " ".join(c for c in row if c)
        if not joined.strip():
            continue
        m_hdr = re.search(r"Plan tháng thứ\s*(\d+)\s*\(([^)]+)\)", joined, re.IGNORECASE)
        if m_hdr:
            m_num = int(m_hdr.group(1))
            cur_month_code = f"T{m_num}"
            cur_month_label = f"T{m_num} ({m_hdr.group(2).strip()})"
            cur_okr = ""
            cur_category = ""
            continue
        if cell(row, 0) == "Mục tiêu" and cell(row, 1) == "Hạng mục công việc":
            continue
        if "TRỞ VỀ DANH MỤC" in joined:
            continue

        c0 = cell(row, 0)
        c1 = cell(row, 1)
        c2 = cell(row, 2)
        if c0:
            cur_okr = c0.splitlines()[0].strip()
        if c1:
            cur_category = c1.strip()
        if not c2:
            continue

        seq += 1
        prio_raw = cell(row, 3)
        pic = cell(row, 4) or "Chưa gán"
        support = cell(row, 5)
        reviewer = cell(row, 6)
        start_iso = parse_ddmm_date(cell(row, 7))
        deadline_iso = parse_ddmm_date(cell(row, 8))
        status_raw = cell(row, 9)
        link = cell(row, 10)
        note = cell(row, 11)

        status_norm = normalize_status(status_raw)
        owner_team = normalize_owner_team(pic, support)
        prio = normalize_priority(prio_raw, c2)
        contract_code = infer_contract_code(cur_category, c2)

        overdue_days = 0
        if deadline_iso and status_norm not in {"Done / Verified", "Tạm ngưng"}:
            dl_date = datetime.date.fromisoformat(deadline_iso)
            if TODAY > dl_date:
                overdue_days = (TODAY - dl_date).days

        # Override overdue from explicit "quá hạn dd/mm" in notes if larger
        m_oh = re.search(r"quá hạn\s+(\d{1,2}/\d{1,2})", note.lower())
        if m_oh and status_norm not in {"Done / Verified"}:
            oh_iso = parse_ddmm_date(m_oh.group(1))
            if oh_iso:
                oh_days = (TODAY - datetime.date.fromisoformat(oh_iso)).days
                if oh_days > overdue_days:
                    overdue_days = oh_days

        tasks.append({
            "id": f"{cur_month_code}-{seq:03d}",
            "month_code": cur_month_code,
            "month_label": cur_month_label,
            "okr": cur_okr or "Kế hoạch triển khai",
            "contract_code": contract_code,
            "category": cur_category,
            "detail": c2,
            "priority": prio,
            "owner_team": owner_team,
            "pic": pic,
            "support": support,
            "reviewer": reviewer,
            "start": start_iso or "",
            "deadline": deadline_iso or "",
            "overdue_days": overdue_days,
            "status": status_norm,
            "link": link if link.startswith("http") else "",
            "note": note,
        })

    return tasks


def parse_tech_checklist(rows: list[list[str]]) -> list[dict[str, Any]]:
    items = []
    for row in rows:
        num = cell(row, 0)
        if not num or not num.isdigit():
            continue
        prio = cell(row, 1) or "P2"
        title = cell(row, 2)
        page_group = cell(row, 3)
        action = cell(row, 4)
        acceptance = cell(row, 5)
        sample_url = cell(row, 6)
        owner = cell(row, 7) or "CRV"
        deadline = cell(row, 8)
        dev_status = cell(row, 9) or "Chưa bắt đầu"
        deploy_date = cell(row, 10)
        ticket = cell(row, 11)
        qa_result = cell(row, 12)
        gtv_next = cell(row, 13)

        # Derive 2-step QA status
        qa_low = qa_result.lower()
        dev_low = dev_status.lower()
        if "chưa đạt" in qa_low or "fail" in qa_low:
            two_step = "QA Fail - Cần sửa lại"
        elif any(k in qa_low for k in ["cần setup", "vẫn xót", "cần bổ sung", "còn lại 1 điểm", "chưa có thông báo"]):
            two_step = "QA Partial - Cần bổ sung"
        elif "đã đạt" in qa_low:
            two_step = "Live Verified"
        elif "đã deploy" in dev_low:
            two_step = "Dev Done - Chờ GTV QA"
        elif "đang làm" in dev_low:
            two_step = "CRV Đang làm"
        else:
            two_step = "Pending CRV"

        items.append({
            "id": f"TECH-{int(num):02d}",
            "num": int(num),
            "priority": prio,
            "title": title,
            "page_group": page_group,
            "action": action,
            "acceptance": acceptance,
            "sample_url": sample_url,
            "owner": owner,
            "deadline": deadline,
            "dev_status": dev_status,
            "two_step_status": two_step,
            "deploy_date": deploy_date,
            "ticket": ticket,
            "qa_result": qa_result,
            "gtv_next": gtv_next,
        })
    return items


def build_crv_dependencies(tasks: list[dict[str, Any]], tech_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build consolidated Client Dependency & SLA Tracker from T8 CRV tasks + P0/P1 Tech items."""
    deps = []
    dep_idx = 0

    # 1. Open Technical P0 & QA Fail / QA Partial items from Checklist ưu tiên
    for t in tech_items:
        if t["two_step_status"] == "Live Verified":
            continue
        if t["priority"] == "P0" or t["two_step_status"] in {"QA Fail - Cần sửa lại", "QA Partial - Cần bổ sung", "Dev Done - Chờ GTV QA"}:
            dep_idx += 1
            # P0 technical was agreed 27/11, target 04/12
            handover = "2026-11-27"
            deadline = "2026-12-04" if t["priority"] == "P0" else "2026-12-11"
            overdue = max(0, (TODAY - datetime.date.fromisoformat(deadline)).days) if t["two_step_status"] != "Live Verified" else 0
            deps.append({
                "id": f"DEP-{dep_idx:02d}",
                "priority": t["priority"],
                "stream": "Technical SEO",
                "title": f"[Tech #{t['num']}] {t['title']}",
                "crv_team": "Dev CRV",
                "gtv_pic": "Huy / Phong",
                "handover_date": handover,
                "deadline": deadline,
                "overdue_days": overdue,
                "status_2step": t["two_step_status"],
                "kpi_impact": "Khôi phục 244K click/tháng & 3,7M PV Job Listing (Googlebot cắt HTML/link)",
                "link": t["ticket"] or f"https://docs.google.com/spreadsheets/d/{TECH_SHEET_ID}/edit?gid=988201818",
                "note": (t["qa_result"].splitlines()[0] if t["qa_result"] else t["dev_status"])[:180],
            })

    # 2. All T8 (Dec 2026) tasks owned by CRV (excluding generic P0 technical row already expanded above)
    for task in tasks:
        if task["month_code"] != "T8":
            continue
        if task["owner_team"] != "CRV":
            continue
        if task["status"] == "Done / Verified":
            continue
        if task["category"] == "Technical" and "các hạng mục technical p0" in task["detail"].lower():
            continue

        dep_idx += 1
        pic_low = task["pic"].lower()
        if "product" in pic_low:
            crv_team = "Product CRV"
        elif "dev" in pic_low:
            crv_team = "Dev CRV"
        else:
            crv_team = "Team CRV"

        if task["status"] == "Chậm":
            st2 = "Quá hạn SLA - Cần Escalate"
        elif task["status"] == "Đang làm":
            st2 = "CRV Đang làm"
        else:
            st2 = "Pending CRV"

        # Impact mapping
        cat_low = task["category"].lower()
        if "ngành nghề" in cat_low or "menu" in cat_low or "việc làm liên quan" in cat_low:
            impact = "Mở rộng Pageview Job Listing (KPI T12: 3,72M PV)"
        elif "job detail" in cat_low or "tạo cv" in cat_low:
            impact = "Đẩy PV Job Detail (3,40M) & cụm Tool/CV (146,8K)"
        elif "hub" in cat_low or "form" in cat_low or "ux/ui" in cat_low or "widget" in cat_low:
            impact = "Giữ Applythanks T12 (92.497 lượt) & nâng CR ≥1,5%"
        elif "vệ tinh" in cat_low:
            impact = "Đẩy tốc độ build hệ sinh thái tăng DR/RD"
        else:
            impact = "Hỗ trợ phục hồi ranking & KPI T12"

        first_line = task["detail"].splitlines()[0].strip()
        deps.append({
            "id": f"DEP-{dep_idx:02d}",
            "priority": task["priority"],
            "stream": task["category"],
            "title": first_line[:130],
            "crv_team": crv_team,
            "gtv_pic": task["support"] or "Huy",
            "handover_date": task["start"] or "2026-11-27",
            "deadline": task["deadline"] or "2026-12-31",
            "overdue_days": task["overdue_days"],
            "status_2step": st2,
            "kpi_impact": impact,
            "link": task["link"] or f"https://docs.google.com/spreadsheets/d/{MAIN_SHEET_ID}/edit?gid=50044443",
            "note": task["note"][:180],
        })

    # Sort: P0 first, then overdue_days desc
    prio_rank = {"P0": 0, "P1": 1, "P2": 2}
    deps.sort(key=lambda x: (prio_rank.get(x["priority"], 9), -x["overdue_days"]))
    return deps


def parse_q3_okrs(rows: list[list[str]]) -> list[dict[str, Any]]:
    okrs = []
    cur_obj = ""
    for row in rows:
        c0 = cell(row, 0)
        c1 = cell(row, 1)
        if not c0 and not c1:
            continue
        if c0 == "Objectives" or "OKR QUÝ III" in c0:
            continue
        if c0:
            cur_obj = c0
        if c1:
            okrs.append({
                "objective": cur_obj.splitlines()[0],
                "kr": c1.splitlines()[0],
                "kr_full": c1,
                "start": cell(row, 2),
                "deadline": cell(row, 3),
                "link": cell(row, 4),
                "pic": cell(row, 5),
                "support": cell(row, 6),
                "status": normalize_status(cell(row, 7)),
                "note": cell(row, 8),
            })
    return okrs


def build_changelog() -> list[dict[str, Any]]:
    return [
        {
            "date": "2026-12-04",
            "type": "GTV QA Fact-check",
            "scope": "Technical P0/P1 (#1, #2, #3, #4, #5, #9)",
            "summary": "Nghiệm thu production build mới 04/12: Lỗi #2 (head metadata), #3 (H1 server 210 URL) & #4 (link phân trang href) cơ bản ĐẠT (còn vài điểm nhỏ ở canonical trang 2 & thông báo địa giới). Lỗi #1 (HTML Job Listing) CHƯA ĐẠT: bỏ sạch vector nhưng 83/100 URL vẫn >2MB do bảng dịch next-intl (919KB) + bài tool (300KB). Lỗi #5 & #9 cần bổ sung H1 sót & thẻ noindex. Lỗi P0 #19 (Job Listing 0 tin mở index) chưa bắt đầu.",
            "impact": "Mở khóa phần head/H1, nhưng HTML >2MB & trang 0 tin vẫn chặn crawl/ranking Job Listing",
            "severity": "critical",
        },
        {
            "date": "2026-12-01",
            "type": "Google Core Update",
            "scope": "Toàn site (SpySERP tracking)",
            "summary": "Biến động thứ hạng sau Google Core Update: Top 3 Location phục hồi nhẹ (9,3% → 11,6%), T×L (39,7% → 46,1%), Title/Industry (35,1% → 42,0%); Top 10 giữ ~90%. Tạm giữ Textlink Sidebar đến khi P0 live & update ổn định.",
            "impact": "Thứ hạng dao động ngắn hạn; chưa có GSC sau 24/11 do SA thiếu quyền",
            "severity": "warning",
        },
        {
            "date": "2026-11-27",
            "type": "Chốt Phạm vi Technical",
            "scope": "Job Listing & Toàn site (18→20 hạng mục)",
            "summary": "Thống nhất bảng Checklist ưu tiên P0 (4 lỗi), P1 (8+ lỗi), P2 (6+ lỗi) kèm tài liệu kỹ thuật công khai và ticket Autotask (JSK-xx). Thống nhất nguyên tắc kiểm chứng production sau release.",
            "impact": "Thiết lập hàng rào kiểm soát chất lượng giữa GTV & Dev CRV",
            "severity": "info",
        },
        {
            "date": "2026-11-19",
            "type": "CRV Rollback",
            "scope": "Job Listing 0 tin & Trang quận",
            "summary": "Đợt rollback ngày 19/11 của CRV làm một số trang Job Listing 0 tin bị mở index lại và ảnh hưởng quy tắc canonical/noindex trang quận việc làm tương tự.",
            "impact": "Cần Dev kiểm tra lại rule sau rollback (đưa vào P1 #21)",
            "severity": "warning",
        },
        {
            "date": "2026-10-22",
            "type": "CRV Release UX/UI",
            "scope": "Job Listing giao diện mới",
            "summary": "Golive giao diện Job Listing mới; số trang xem/phiên giảm nhẹ 7,4 → 7,0 (nghi do khối việc làm đề xuất hiển thị ít job hơn).",
            "impact": "Tác động trực tiếp đến Pageview/Session (T10 PV 60,7% KH, T11 41,8% KH)",
            "severity": "warning",
        },
        {
            "date": "2026-10-05",
            "type": "CRV Release / Incident",
            "scope": "/viec-lam-tuong-tu/ & cấu trúc URL",
            "summary": "Golive đầu T10 khiến ~1.975 URL /viec-lam-tuong-tu/ mất hiển thị (Clicks −68%, mất ~7,1K PV/ngày và ~58 Apply/ngày), đồng thời bộc lộ phân mảnh trùng URL có dấu/chữ hoa và kl vs c..l.",
            "impact": "Nguyên nhân lớn gây hụt PV T10–T11 ngoài yếu tố mùa vụ",
            "severity": "critical",
        },
        {
            "date": "2026-10-06",
            "type": "Governance C-level",
            "scope": "Báo cáo tháng & điều hành",
            "summary": "Giám đốc vận hành CareerViet chốt đổi format báo cáo tháng sang Deck điều hành 6–7 slide (Chiến lược → Kết quả kinh doanh → Thị trường/Đối thủ → Quyết định cần chốt), phụ lục chi tiết gửi kèm.",
            "impact": "Chuẩn hóa giao tiếp cấp điều hành từ T10/2026",
            "severity": "info",
        },
    ]


def build_decisions() -> list[dict[str, Any]]:
    return [
        {
            "id": "DEC-01",
            "priority": "P0",
            "topic": "Chốt 1 bộ số KPI duy nhất cho nghiệm thu HĐ (78,29M vs 85,01M PV)",
            "owner": "Account GTV + Đầu mối CRV (Phúc Anh)",
            "deadline": "2026-12-13",
            "mode": "internal",
            "detail": "Bảng phân bổ tháng & Run-rate đang là 78.286.771 PV / 1.024.177 Apply, lệch với Bảng cam kết HĐ 85.007.480 PV / 1.105.738 Apply. Cần chốt bằng văn bản để đồng bộ nghiệm thu & sửa lỗi thiếu T12 ở tab Phúc Anh Track.",
        },
        {
            "id": "DEC-02",
            "priority": "P0",
            "topic": "Chốt lịch deploy cho 2 lỗi Technical P0 đang chặn (#1 HTML <2MB & #19 Trang 0 tin mở index) + đóng điểm tồn #5, #9",
            "owner": "Dev Lead CRV + PO CRV",
            "deadline": "2026-12-11",
            "mode": "both",
            "detail": "Build 04/12 đã đạt #2, #3, #4 (còn điểm nhỏ), nhưng #1 vẫn 83/100 URL >2MB (do bảng dịch next-intl 919KB + bài tool 300KB) và P0 #19 (Job Listing 0 tin mở index sau rollback 19/11) chưa bắt đầu. Cần chốt ngày fix để mở lại đợt đẩy Textlink & phục hồi PV trước đỉnh Tết.",
        },
        {
            "id": "DEC-03",
            "priority": "P1",
            "topic": "Chốt danh sách Ngành nghề mở mới trên menu & ngày golive Hub Tất cả việc làm / Tạo CV",
            "owner": "Product Lead CRV",
            "deadline": "2026-12-15",
            "mode": "both",
            "detail": "Hạng mục mở cấu trúc ngành quá hạn từ 13/11; duyệt UI Tạo CV quá hạn 08/12; Form đăng tin NTD quá hạn 20/11. Cần chốt ngày golive cứng hoặc ghi nhận điều chỉnh phạm vi KPI T12.",
        },
        {
            "id": "DEC-04",
            "priority": "P1",
            "topic": "Cấp quyền Service Account GSC/GA4 & bổ sung tracking sản lượng T7–T8",
            "owner": "PO CRV (quyền GSC/GA4) + Account GTV (Tracking SL)",
            "deadline": "2026-12-13",
            "mode": "both",
            "detail": "Thiếu quyền SA khiến chưa đo được GSC sau 24/11 sau Core Update; đồng thời cần cập nhật số Content/Onpage/RD thực tế tháng 11–12 vào Sổ cái HĐ (M08, M09, M10, M14).",
        },
    ]


def build_recovery_scenarios(runrate: dict[str, Any]) -> dict[str, Any]:
    """Compute 5-month recovery schedules (T12/2026–T04/2027) for 100% and 80% KPI goals."""
    months = runrate["months"]
    # Baseline T11/2026 actuals (index 6) for multiplier comparison
    t11_pv = months[6]["pv_actual"] or 3_111_277
    t11_ap = months[6]["apply_actual"] or 55_833

    # Remaining months (from index 7 onward = T8..T12)
    rem_meta = [
        {"code": "T8", "label": "T12/2026", "days": 31, "w_pv": 0.13, "w_ap": 0.15, "phase": "Pha 1: Mở khóa P0 & Cầm máu"},
        {"code": "T9", "label": "T1/2027", "days": 31, "w_pv": 0.15, "w_ap": 0.16, "phase": "Pha 2: Cận Tết + Tool/Blog/CV"},
        {"code": "T10", "label": "T2/2027", "days": 28, "w_pv": 0.20, "w_ap": 0.19, "phase": "Pha 3: Mở sóng sau Tết (06/02)"},
        {"code": "T11", "label": "T3/2027", "days": 31, "w_pv": 0.27, "w_ap": 0.26, "phase": "Pha 3: Đỉnh tuyển dụng sau Tết"},
        {"code": "T12", "label": "T4/2027", "days": 30, "w_pv": 0.25, "w_ap": 0.24, "phase": "Pha 3: Duy trì đỉnh & Nghiệm thu"},
    ]
    # Attach YoY from months[7..11]
    for i, rm in enumerate(rem_meta):
        src = months[7 + i]
        rm["pv_yoy"] = src["pv_yoy"]
        rm["apply_yoy"] = src["apply_yoy"]
        rm["orig_pv_target"] = src["pv_target"]
        rm["orig_apply_target"] = src["apply_target"]

    # If more than 7 months get reported in future syncs, sum T5..T11 explicitly as 7M baseline,
    # and also track total cumulative actual to date
    reported_7m_pv = sum((m["pv_actual"] or 0) for m in months[:7])
    reported_7m_ap = sum((m["apply_actual"] or 0) for m in months[:7])

    def alloc(total_need: int, weights: list[float]) -> list[int]:
        vals = [int(round(total_need * w)) for w in weights]
        vals[-1] += total_need - sum(vals)
        return vals

    def make_plan(base_key: str, base_label: str, pct: float, pv_annual: int, ap_annual: int) -> dict[str, Any]:
        pv_goal = int(round(pv_annual * pct))
        ap_goal = int(round(ap_annual * pct))
        pv_need = max(0, pv_goal - reported_7m_pv)
        ap_need = max(0, ap_goal - reported_7m_ap)

        pvs = alloc(pv_need, [r["w_pv"] for r in rem_meta])
        aps = alloc(ap_need, [r["w_ap"] for r in rem_meta])

        rows = []
        for i, rm in enumerate(rem_meta):
            pv_m = pvs[i]
            ap_m = aps[i]
            pv_day = round(pv_m / rm["days"])
            ap_day = round(ap_m / rm["days"])
            cr = round((ap_m / pv_m) * 100, 2) if pv_m else 0.0
            pv_yoy_pct = round(((pv_m / rm["pv_yoy"]) - 1) * 100, 1) if rm["pv_yoy"] else None
            ap_yoy_pct = round(((ap_m / rm["apply_yoy"]) - 1) * 100, 1) if rm["apply_yoy"] else None
            rows.append({
                "code": rm["code"],
                "label": rm["label"],
                "days": rm["days"],
                "phase": rm["phase"],
                "weight_pv_pct": round(rm["w_pv"] * 100),
                "weight_ap_pct": round(rm["w_ap"] * 100),
                "pv_target": pv_m,
                "pv_per_day": pv_day,
                "pv_vs_t11_x": round(pv_m / t11_pv, 2),
                "pv_yoy": rm["pv_yoy"],
                "pv_yoy_pct": pv_yoy_pct,
                "apply_target": ap_m,
                "apply_per_day": ap_day,
                "apply_vs_t11_x": round(ap_m / t11_ap, 2),
                "apply_yoy": rm["apply_yoy"],
                "apply_yoy_pct": ap_yoy_pct,
                "req_cr_pct": cr,
            })

        return {
            "key": base_key,
            "label": base_label,
            "scenario_pct": int(pct * 100),
            "pv_annual_goal": pv_goal,
            "apply_annual_goal": ap_goal,
            "pv_5m_need": pv_need,
            "apply_5m_need": ap_need,
            "pv_avg_month": round(pv_need / 5),
            "apply_avg_month": round(ap_need / 5),
            "months": rows,
        }

    sheet_pv = runrate["pv"]["sheet_annual_target"]
    sheet_ap = runrate["apply"]["sheet_annual_target"]
    contract_pv = runrate["pv"]["contract_annual_target"]
    contract_ap = runrate["apply"]["contract_annual_target"]

    return {
        "baseline_7m_pv": reported_7m_pv,
        "baseline_7m_apply": reported_7m_ap,
        "t11_pv": t11_pv,
        "t11_apply": t11_ap,
        "tet_2027_date": "2027-02-06",
        "gate_date": "2027-01-15",
        "plans": {
            "sheet_100": make_plan("sheet_100", "Đạt 100% KPI (Chuẩn Sheet 78,29M / 1,024M)", 1.0, sheet_pv, sheet_ap),
            "sheet_80": make_plan("sheet_80", "Backup 80% KPI (Chuẩn Sheet 62,63M / 819,3K)", 0.8, sheet_pv, sheet_ap),
            "contract_100": make_plan("contract_100", "Đạt 100% KPI (Chuẩn HĐ 2904: 85,01M / 1,106M)", 1.0, contract_pv, contract_ap),
            "contract_80": make_plan("contract_80", "Backup 80% KPI (Chuẩn HĐ 2904: 68,01M / 884,6K)", 0.8, contract_pv, contract_ap),
        },
        "engines": [
            {
                "id": "ENG-1",
                "name": "Động cơ 1 — Mở khóa Technical P0 & Phục hồi nền Job Listing",
                "scope": "Bắt buộc cho cả 80% & 100%",
                "deadline": "2026-12-20",
                "actions": "Fix dứt điểm lỗi #1 (HTML <2MB, cắt 919KB next-intl + 300KB bài tool), #19 (JL 0 tin mở index), #5 & #9; hoàn thành 180 bài Audit JL + sửa 1.119 cặp Dynamic Link; xong P0 mở lại Textlink Sidebar (2.400 link/tháng) & báo PR vào URL chính.",
                "impact": "Khôi phục nền JL từ 1,5M lên 2,7–3,0M PV/tháng (T12–T1) và 4,5–5,5M (T3)",
            },
            {
                "id": "ENG-2",
                "name": "Động cơ 2 — Tăng Pageviews / Session (7,0 → 7,8–8,0)",
                "scope": "Đòn bẩy nhân PV cho cả 80% & 100%",
                "deadline": "2026-12-31",
                "actions": "Sửa khối Việc làm đề xuất/liên quan trên JL, JD & Job Expired (301/410); chèn gợi ý 5–10 job liên quan ngay trên trang /applythanks/; golive 11 Template Job Detail + Hub Tất cả việc làm + Job Card mới.",
                "impact": "+500K – 900K PV/tháng không cần thêm click Google",
            },
            {
                "id": "ENG-3",
                "name": "Động cơ 3 — Giữ CR ≥ 1,55%–1,80% để khóa KPI Apply CV",
                "scope": "Bảo vệ Apply đạt 95–100% ngay cả khi PV ở mức 80%",
                "deadline": "2027-01-10",
                "actions": "Giữ ≥20.000 URL Google Jobs/ngày & ≥3.000–5.000 Apply/tháng; phủ Contextual Bridge Widget (Blog → JL/JD); đẩy Landing Thời vụ/Part-time Tết; chốt gợi ý tiêu đề form đăng tin NTD.",
                "impact": "Apply T11 đã đạt CR 1,79%; duy trì CR ≥1,55% giúp Apply vượt nhanh tiến độ PV",
            },
            {
                "id": "ENG-4",
                "name": "Động cơ 4 — Mở nguồn Traffic mới (Ngành nghề, Tạo CV/Tool, Job×Company)",
                "scope": "Điều kiện bắt buộc để đánh lên 100% KPI",
                "deadline": "2027-01-15",
                "actions": "CRV chốt & mở tầng URL Ngành nghề + Sub-cate trên menu + Địa giới mới; golive subfolder Tạo CV/Mẫu CV + 4 Tool mới (Lương T13, Thưởng Tết, OT, Trợ cấp thôi việc) + 40 bài Blog bổ trợ; đẩy cụm Job×Company & AI/Remote.",
                "impact": "Mở thêm trần 1,5M–3,0M PV/tháng vào mùa cao điểm T2–T4/2027",
            },
        ],
        "gate_criteria": [
            {"id": "G1", "criterion": "Technical P0 (#1 HTML <2MB, #19 trang 0 tin, #5 quận/huyện) đạt Live Verified 100% trên production", "owner": "Dev CRV + GTV QA", "target_date": "2026-12-20"},
            {"id": "G2", "criterion": "CRV chốt & golive Cấu trúc Ngành nghề + Subfolder Tạo CV/Mẫu CV + 4 Tool mới", "owner": "PO / Product CRV", "target_date": "2027-01-15"},
            {"id": "G3", "criterion": "Run-rate Organic Pageview tháng 12/2026 đạt ≥ 5,7M PV (để giữ cửa 100%); nếu 3,7M–4,4M → kích hoạt Backup 80%", "owner": "SEO Lead + Account", "target_date": "2027-01-05"},
        ],
    }


def build_excel_workbook(data: dict[str, Any], out_path: Path) -> None:
    """Create a polished 5-tab Google-Sheets-ready Master Scope Control Workbook with live formulas."""
    wb = Workbook()

    # Palette
    navy = PatternFill("solid", fgColor="0F172A")
    slate = PatternFill("solid", fgColor="1E293B")
    sub_hdr = PatternFill("solid", fgColor="E2E8F0")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    red_bg = PatternFill("solid", fgColor="FEE2E2")
    amber_bg = PatternFill("solid", fgColor="FEF3C7")
    green_bg = PatternFill("solid", fgColor="DCFCE7")
    blue_bg = PatternFill("solid", fgColor="DBEAFE")

    f_title = Font(name="Arial", size=14, bold=True, color="FFFFFF")
    f_sub = Font(name="Arial", size=10, italic=True, color="CBD5E1")
    f_hdr = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    f_sec = Font(name="Arial", size=11, bold=True, color="0F172A")
    f_body = Font(name="Arial", size=10, color="0F172A")
    f_bold = Font(name="Arial", size=10, bold=True, color="0F172A")
    f_red = Font(name="Arial", size=10, bold=True, color="B91C1C")
    f_amber = Font(name="Arial", size=10, bold=True, color="B45309")
    f_green = Font(name="Arial", size=10, bold=True, color="15803D")

    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_banner(ws, max_col: int, title: str, subtitle: str):
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
        c1 = ws.cell(1, 1, title)
        c1.font = f_title
        c1.fill = navy
        c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[1].height = 30
        c2 = ws.cell(2, 1, subtitle)
        c2.font = f_sub
        c2.fill = slate
        c2.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[2].height = 20

    def style_header_row(ws, row_idx: int, headers: list[str]):
        ws.row_dimensions[row_idx].height = 28
        for col_idx, h in enumerate(headers, 1):
            c = ws.cell(row_idx, col_idx, h)
            c.font = f_hdr
            c.fill = navy
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = border

    # =========================================================================
    # TAB 1: 1_EXEC_DASHBOARD
    # =========================================================================
    ws1 = wb.active
    ws1.title = "1_EXEC_DASHBOARD"
    ws1.views.sheetView[0].showGridLines = True
    style_banner(
        ws1,
        10,
        "CAREERVIET SEO — EXECUTIVE SCOPE CONTROL DASHBOARD",
        f"Kỳ HĐ: 01/05/2026 – 30/04/2027 (12 tháng) · Sync: {data['meta']['synced_at']} · Công thức liên kết tự động từ Tab 2–5",
    )

    # Summary KPI cards (formula-linked!)
    ws1.cell(4, 1, "I. TỔNG QUAN PHẠM VI & TIẾN ĐỘ HỢP ĐỒNG").font = f_sec
    sum_headers = ["Chỉ số điều hành", "Giá trị hiện tại", "Mục tiêu / Ngưỡng", "Tỷ lệ / Chênh lệch", "Trạng thái / Cảnh báo"]
    style_header_row(ws1, 5, sum_headers)

    rr = data["runrate"]
    summary_rows = [
        ("Tiến độ thời gian dự án", rr["months_reported"], 12, "=B6/C6", "Đang ở Tháng 8 (12/2026) — 5 tháng cuối gánh KPI lớn"),
        ("Organic Pageview lũy kế (T5–T11)", rr["pv"]["cum_actual"], rr["pv"]["cum_target"], "=B7/C7", "T10 đạt 60,7% · T11 tụt 41,8% — cần mở khóa P0 Technical"),
        ("Apply CV lũy kế (T5–T11)", rr["apply"]["cum_actual"], rr["apply"]["cum_target"], "=B8/C8", "T11 đạt 58,3% KH nhưng YoY +6,36% · CR tăng 1,8%"),
        ("Số hạng mục HĐ hoàn thành (In-Scope)", '=COUNTIFS(\'2_SCOPE_LEDGER\'!B5:B22,"In-Scope (HĐ)",\'2_SCOPE_LEDGER\'!N5:N22,"Hoàn thành")', '=COUNTIF(\'2_SCOPE_LEDGER\'!B5:B22,"In-Scope (HĐ)")', "=IF(C9>0,B9/C9,0)", "Theo dõi đủ 14 hạng mục nguyên liệu (M01–M14)"),
        ("Tổng giá trị gói công việc (Chưa VAT) 🔒", '=SUMIF(\'2_SCOPE_LEDGER\'!B5:B22,"In-Scope (HĐ)",\'2_SCOPE_LEDGER\'!L5:L22)', 978500000, "=B10/C10", "Cộng phí KPI 692.189.190đ + VAT 8% = 1.804.344.325đ"),
        ("Số đầu việc Extra / Vượt cam kết", '=COUNTIF(\'2_SCOPE_LEDGER\'!B5:B22,"Extra / Vượt cam kết")', 0, "Extra", "Site vệ tinh, 450 Social, 3 bộ GGS, Widget/Audit 180 URL"),
        ("Blocker phía CRV đang mở", '=COUNTIF(\'3_CRV_DEPENDENCIES\'!J5:J60,"<>Live Verified")', 0, '=COUNTIF(\'3_CRV_DEPENDENCIES\'!I5:I60,">0")&" quá hạn"', "Cần mở tab 3_CRV_DEPENDENCIES rà hàng tuần"),
        ("Lỗi Technical P0/P1 chưa Verified", '=COUNTIFS(\'5_TECH_QA_CHANGELOG\'!B5:B30,"P0",\'5_TECH_QA_CHANGELOG\'!G5:G30,"<>Live Verified")', 4, "P0 Critical", "3/4 lỗi P0 QA Fail ngày 04/12 (HTML >2MB, Phân trang, Quận)"),
    ]
    for idx, rdata in enumerate(summary_rows, start=6):
        ws1.row_dimensions[idx].height = 22
        for c_i, val in enumerate(rdata, 1):
            c = ws1.cell(idx, c_i, val)
            c.border = border
            c.font = f_bold if c_i in {1, 2} else f_body
            if idx % 2 == 1:
                c.fill = zebra
            if c_i in {2, 3} and isinstance(val, (int, float)) and val >= 1000:
                c.number_format = "#,##0"
            if c_i == 4 and str(val).startswith("="):
                c.number_format = "0.0%"
            if c_i == 2 and idx == 10:
                c.number_format = "#,##0"
            c.alignment = Alignment(horizontal="right" if c_i in {2, 3, 4} else "left", vertical="center", wrap_text=True)

    # Monthly Run-rate Table on Exec Dashboard
    ws1.cell(16, 1, "II. RUN-RATE KPI 12 THÁNG (T5/2026 – T4/2027)").font = f_sec
    rr_headers = ["Tháng", "Kỳ", "PV Mục tiêu", "PV Thực tế", "% PV", "PV YoY %", "Apply Mục tiêu", "Apply Thực tế", "% Apply", "CR (%)"]
    style_header_row(ws1, 17, rr_headers)
    for idx, m in enumerate(rr["months"], start=18):
        ws1.row_dimensions[idx].height = 20
        vals = [
            m["code"],
            m["label"],
            m["pv_target"],
            m["pv_actual"] if m["pv_actual"] is not None else "",
            f'=IF(D{idx}="","",D{idx}/C{idx})',
            (m["pv_yoy_pct"] / 100) if m["pv_yoy_pct"] is not None else "",
            m["apply_target"],
            m["apply_actual"] if m["apply_actual"] is not None else "",
            f'=IF(H{idx}="","",H{idx}/G{idx})',
            f'=IF(OR(D{idx}="",H{idx}=""),"",H{idx}/D{idx})',
        ]
        for c_i, v in enumerate(vals, 1):
            c = ws1.cell(idx, c_i, v)
            c.border = border
            c.font = f_body
            if idx % 2 == 1:
                c.fill = zebra
            if c_i in {3, 4, 7, 8}:
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif c_i in {5, 6, 9, 10}:
                c.number_format = "0.0%" if c_i != 10 else "0.00%"
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="center", vertical="center")
        # Highlight weak PV months
        if m["pv_pct"] is not None and m["pv_pct"] < 70:
            ws1.cell(idx, 5).fill = red_bg
            ws1.cell(idx, 5).font = f_red
        elif m["pv_pct"] is not None and m["pv_pct"] >= 100:
            ws1.cell(idx, 5).fill = green_bg
            ws1.cell(idx, 5).font = f_green

    # Total row
    tot_r = 30
    ws1.row_dimensions[tot_r].height = 24
    ws1.cell(tot_r, 1, "TỔNG 12T").font = f_bold
    ws1.cell(tot_r, 2, "Kế hoạch Sheet").font = f_bold
    ws1.cell(tot_r, 3, "=SUM(C18:C29)").number_format = "#,##0"
    ws1.cell(tot_r, 4, "=SUM(D18:D29)").number_format = "#,##0"
    ws1.cell(tot_r, 5, "=D30/SUMIF(D18:D29,\">0\",C18:C29)").number_format = "0.0%"
    ws1.cell(tot_r, 6, "Lũy kế")
    ws1.cell(tot_r, 7, "=SUM(G18:G29)").number_format = "#,##0"
    ws1.cell(tot_r, 8, "=SUM(H18:H29)").number_format = "#,##0"
    ws1.cell(tot_r, 9, "=H30/SUMIF(H18:H29,\">0\",G18:G29)").number_format = "0.0%"
    ws1.cell(tot_r, 10, "=H30/D30").number_format = "0.00%"
    for c_i in range(1, 11):
        c = ws1.cell(tot_r, c_i)
        c.fill = sub_hdr
        c.font = f_bold
        c.border = border

    # Contract comparison row (Internal note)
    con_r = 31
    ws1.row_dimensions[con_r].height = 22
    ws1.cell(con_r, 1, "HĐ 2904").font = f_red
    ws1.cell(con_r, 2, "⚠ Lệch số HĐ").font = f_red
    ws1.cell(con_r, 3, 85007480).number_format = "#,##0"
    ws1.cell(con_r, 4, "=C31-C30").number_format = "+#,##0;-#,##0"
    ws1.cell(con_r, 5, "Chênh PV")
    ws1.cell(con_r, 7, 1105738).number_format = "#,##0"
    ws1.cell(con_r, 8, "=G31-G30").number_format = "+#,##0;-#,##0"
    ws1.cell(con_r, 9, "Chênh Apply")
    ws1.cell(con_r, 10, "Cần chốt")
    for c_i in range(1, 11):
        c = ws1.cell(con_r, c_i)
        c.fill = amber_bg
        c.border = border

    ws1.freeze_panes = "A6"
    widths1 = [34, 18, 18, 16, 44, 12, 16, 16, 14, 14]
    for i, w in enumerate(widths1, 1):
        ws1.column_dimensions[get_column_letter(i)].width = w

    # =========================================================================
    # TAB 2: 2_SCOPE_LEDGER
    # =========================================================================
    ws2 = wb.create_sheet("2_SCOPE_LEDGER")
    style_banner(
        ws2,
        15,
        "SỔ CÁI PHẠM VI HỢP ĐỒNG — 14 HẠNG MỤC NGUYÊN LIỆU (M01–M14) & EXTRA/CR",
        "Lưu ý bảo mật: Cột K–L (Đơn giá & Thành tiền) chỉ dùng nội bộ GTV — ẩn cột K:L khi chia sẻ Client Mode",
    )
    h2 = [
        "Mã HĐ", "Phân loại phạm vi", "Nhóm", "Hạng mục công việc", "ĐVT",
        "SL Cam kết", "SL Thực tế (GTV)", "SL Nghiệm thu (CRV)", "% Hoàn thành",
        "Còn lại", "Đơn giá (VND) 🔒", "Thành tiền (VND) 🔒", "Trạng thái",
        "Diễn giải chi tiết", "Ghi chú & Bằng chứng",
    ]
    style_header_row(ws2, 4, h2)

    for idx, item in enumerate(data["scope_ledger"], start=5):
        ws2.row_dimensions[idx].height = 30
        vals = [
            item["code"],
            item["scope_type"],
            item["category"],
            item["name"],
            item["unit"],
            item["qty_committed"],
            item["qty_actual"],
            item["qty_signed"],
            f'=IF(F{idx}>0,MIN(1,G{idx}/F{idx}),IF(G{idx}>0,"Extra",0))',
            f"=MAX(0,F{idx}-G{idx})",
            item["unit_price_vnd"],
            f"=F{idx}*K{idx}",
            item["status"],
            item["desc"][:200],
            item["note"],
        ]
        for c_i, v in enumerate(vals, 1):
            c = ws2.cell(idx, c_i, v)
            c.border = border
            c.font = f_bold if c_i == 1 else f_body
            c.alignment = Alignment(
                horizontal="right" if c_i in {6, 7, 8, 9, 10, 11, 12} else ("center" if c_i in {1, 3, 5, 13} else "left"),
                vertical="center",
                wrap_text=True,
            )
            if c_i in {6, 7, 8, 10, 11, 12}:
                c.number_format = "#,##0"
            elif c_i == 9:
                c.number_format = "0.0%"
            if item["scope_type"].startswith("Extra"):
                c.fill = blue_bg
            elif idx % 2 == 1:
                c.fill = zebra

        st_cell = ws2.cell(idx, 13)
        if item["status"] == "Hoàn thành":
            st_cell.fill = green_bg
            st_cell.font = f_green
        elif "Chậm" in item["status"]:
            st_cell.fill = red_bg
            st_cell.font = f_red
        elif "Đang" in item["status"]:
            st_cell.fill = amber_bg
            st_cell.font = f_amber

    tot2 = 5 + len(data["scope_ledger"])
    ws2.row_dimensions[tot2].height = 24
    ws2.cell(tot2, 1, "TỔNG").font = f_bold
    ws2.cell(tot2, 4, "Tổng gói công việc (In-Scope, chưa VAT)").font = f_bold
    ws2.cell(tot2, 12, f'=SUMIF(B5:B{tot2-1},"In-Scope (HĐ)",L5:L{tot2-1})').number_format = "#,##0"
    for c_i in range(1, 16):
        c = ws2.cell(tot2, c_i)
        c.fill = sub_hdr
        c.font = f_bold
        c.border = border

    dv_scope = DataValidation(type="list", formula1='"In-Scope (HĐ),Extra / Vượt cam kết,Change Request (CR)"', allow_blank=True)
    dv_status2 = DataValidation(type="list", formula1='"Hoàn thành,Đang triển khai,Chậm / Thiếu tracking,Chưa bắt đầu"', allow_blank=True)
    ws2.add_data_validation(dv_scope)
    ws2.add_data_validation(dv_status2)
    dv_scope.add(f"B5:B{tot2+10}")
    dv_status2.add(f"M5:M{tot2+10}")

    ws2.freeze_panes = "E5"
    widths2 = [10, 20, 12, 34, 14, 12, 14, 15, 13, 11, 16, 18, 20, 36, 36]
    for i, w in enumerate(widths2, 1):
        ws2.column_dimensions[get_column_letter(i)].width = w

    # =========================================================================
    # TAB 3: 3_CRV_DEPENDENCIES (Replaces empty 1. VIỆC CẦN PHỐI HỢP)
    # =========================================================================
    ws3 = wb.create_sheet("3_CRV_DEPENDENCIES")
    style_banner(
        ws3,
        13,
        "CLIENT DEPENDENCY & SLA TRACKER (THAY THẾ TAB 1. VIỆC CẦN PHỐI HỢP)",
        "Quy tắc cứng: Dev CRV báo xong = 'Dev Done - Chờ GTV QA'. Chỉ đổi sang 'Live Verified' sau khi GTV kiểm chứng production đạt.",
    )
    h3 = [
        "Mã Blocker", "Priority", "Mảng", "Đầu việc cần CRV phối hợp", "Đội phụ trách (CRV)",
        "PIC theo dõi (GTV)", "Ngày bàn giao", "Deadline cam kết", "Ngày quá hạn SLA",
        "Trạng thái 2 lớp", "Tác động KPI nếu trễ", "Link Spec / Ticket", "Ghi chú thực tế",
    ]
    style_header_row(ws3, 4, h3)

    for idx, d in enumerate(data["crv_dependencies"], start=5):
        ws3.row_dimensions[idx].height = 32
        handover_dt = datetime.date.fromisoformat(d["handover_date"]) if d["handover_date"] else ""
        deadline_dt = datetime.date.fromisoformat(d["deadline"]) if d["deadline"] else ""
        vals = [
            d["id"],
            d["priority"],
            d["stream"],
            d["title"],
            d["crv_team"],
            d["gtv_pic"],
            handover_dt,
            deadline_dt,
            f'=IF(OR(J{idx}="Live Verified",H{idx}=""),0,MAX(0,TODAY()-H{idx}))',
            d["status_2step"],
            d["kpi_impact"],
            d["link"],
            d["note"],
        ]
        for c_i, v in enumerate(vals, 1):
            c = ws3.cell(idx, c_i, v)
            c.border = border
            c.font = f_bold if c_i in {1, 2} else f_body
            c.alignment = Alignment(
                horizontal="center" if c_i in {1, 2, 5, 6, 7, 8, 9, 10} else "left",
                vertical="center",
                wrap_text=True,
            )
            if c_i in {7, 8} and isinstance(v, datetime.date):
                c.number_format = "yyyy-mm-dd"
            if c_i == 9:
                c.number_format = '0" ngày"'
            if idx % 2 == 1:
                c.fill = zebra

        if d["priority"] == "P0":
            ws3.cell(idx, 2).fill = red_bg
            ws3.cell(idx, 2).font = f_red
        elif d["priority"] == "P1":
            ws3.cell(idx, 2).fill = amber_bg
            ws3.cell(idx, 2).font = f_amber

        st3 = ws3.cell(idx, 10)
        if "Fail" in d["status_2step"] or "Quá hạn" in d["status_2step"]:
            st3.fill = red_bg
            st3.font = f_red
        elif "Live Verified" in d["status_2step"]:
            st3.fill = green_bg
            st3.font = f_green
        else:
            st3.fill = amber_bg
            st3.font = f_amber

    dv_st3 = DataValidation(
        type="list",
        formula1='"Pending CRV,CRV Đang làm,Dev Done - Chờ GTV QA,QA Fail - Cần sửa lại,Quá hạn SLA - Cần Escalate,Live Verified,Blocked"',
        allow_blank=True,
    )
    dv_prio = DataValidation(type="list", formula1='"P0,P1,P2"', allow_blank=True)
    ws3.add_data_validation(dv_st3)
    ws3.add_data_validation(dv_prio)
    dv_st3.add(f"J5:J{max(60, 10+len(data['crv_dependencies']))}")
    dv_prio.add(f"B5:B{max(60, 10+len(data['crv_dependencies']))}")

    ws3.freeze_panes = "E5"
    widths3 = [12, 10, 16, 40, 16, 15, 13, 14, 15, 24, 34, 28, 34]
    for i, w in enumerate(widths3, 1):
        ws3.column_dimensions[get_column_letter(i)].width = w

    # =========================================================================
    # TAB 4: 4_MASTER_PLAN (Structured flat table for T7–T8 + recent active)
    # =========================================================================
    ws4 = wb.create_sheet("4_MASTER_PLAN")
    style_banner(
        ws4,
        14,
        "MASTER PLAN CHUẨN HÓA (BẢNG PHẲNG — THAY THẾ CẤU TRÚC NỐI TIẾP CỦA 4. PLAN THÁNG)",
        "Mỗi task bắt buộc gắn Tháng, Mã HĐ (M01–M14 / EX01–04), Owner Team (GTV/CRV) & Deadline chuẩn ISO để lọc tức thì",
    )
    h4 = [
        "Mã Task", "Tháng", "Mục tiêu (OKR)", "Mã HĐ", "Hạng mục", "Chi tiết công việc",
        "Priority", "Owner Team", "PIC", "Start", "Deadline", "Quá hạn", "Trạng thái", "Ghi chú",
    ]
    style_header_row(ws4, 4, h4)

    # Include T7 & T8 tasks (most active) + any non-Done task from earlier months
    active_tasks = [
        t for t in data["master_plan"]
        if t["month_code"] in {"T7", "T8"} or t["status"] not in {"Done / Verified"}
    ]
    for idx, t in enumerate(active_tasks, start=5):
        ws4.row_dimensions[idx].height = 28
        st_dt = datetime.date.fromisoformat(t["start"]) if t["start"] else ""
        dl_dt = datetime.date.fromisoformat(t["deadline"]) if t["deadline"] else ""
        vals = [
            t["id"],
            t["month_code"],
            t["okr"][:60],
            t["contract_code"],
            t["category"],
            t["detail"][:260],
            t["priority"],
            t["owner_team"],
            t["pic"],
            st_dt,
            dl_dt,
            f'=IF(OR(M{idx}="Done / Verified",M{idx}="Tạm ngưng",K{idx}=""),0,MAX(0,TODAY()-K{idx}))',
            t["status"],
            t["note"][:180],
        ]
        for c_i, v in enumerate(vals, 1):
            c = ws4.cell(idx, c_i, v)
            c.border = border
            c.font = f_bold if c_i in {1, 4} else f_body
            c.alignment = Alignment(
                horizontal="center" if c_i in {1, 2, 4, 7, 8, 10, 11, 12, 13} else "left",
                vertical="center",
                wrap_text=True,
            )
            if c_i in {10, 11} and isinstance(v, datetime.date):
                c.number_format = "yyyy-mm-dd"
            if c_i == 12:
                c.number_format = '0" ngày"'
            if idx % 2 == 1:
                c.fill = zebra

        st4 = ws4.cell(idx, 13)
        if t["status"] == "Done / Verified":
            st4.fill = green_bg
            st4.font = f_green
        elif t["status"] == "Chậm":
            st4.fill = red_bg
            st4.font = f_red
        elif t["status"] == "Đang làm":
            st4.fill = amber_bg
            st4.font = f_amber

    ws4.auto_filter.ref = f"A4:N{4+len(active_tasks)}"
    ws4.freeze_panes = "F5"
    widths4 = [11, 8, 28, 9, 18, 44, 9, 12, 15, 12, 12, 11, 16, 30]
    for i, w in enumerate(widths4, 1):
        ws4.column_dimensions[get_column_letter(i)].width = w

    # =========================================================================
    # TAB 5: 5_TECH_QA_CHANGELOG
    # =========================================================================
    ws5 = wb.create_sheet("5_TECH_QA_CHANGELOG")
    style_banner(
        ws5,
        10,
        "TECHNICAL QA BOARD (20 LỖI ƯU TIÊN) & RELEASE / INCIDENT CHANGE LOG",
        f"Đồng bộ trực tiếp từ Sheet Technical ({TECH_SHEET_ID}) + Fact-check Production GTV ngày 04/12/2026",
    )
    h5 = [
        "Mã lỗi", "Priority", "Tên lỗi kỹ thuật", "Nhóm trang ảnh hưởng", "Đội phụ trách",
        "Trạng thái Dev", "Trạng thái QA 2 lớp", "Link Ticket Autotask", "Kết quả GTV Fact-check", "Hướng xử lý tiếp theo",
    ]
    style_header_row(ws5, 4, h5)

    for idx, t in enumerate(data["tech_items"], start=5):
        ws5.row_dimensions[idx].height = 34
        vals = [
            t["id"],
            t["priority"],
            t["title"],
            t["page_group"],
            t["owner"],
            t["dev_status"],
            t["two_step_status"],
            t["ticket"],
            t["qa_result"][:300],
            t["gtv_next"][:250],
        ]
        for c_i, v in enumerate(vals, 1):
            c = ws5.cell(idx, c_i, v)
            c.border = border
            c.font = f_bold if c_i in {1, 2} else f_body
            c.alignment = Alignment(
                horizontal="center" if c_i in {1, 2, 5, 6, 7} else "left",
                vertical="center",
                wrap_text=True,
            )
            if idx % 2 == 1:
                c.fill = zebra

        if t["priority"] == "P0":
            ws5.cell(idx, 2).fill = red_bg
            ws5.cell(idx, 2).font = f_red
        elif t["priority"] == "P1":
            ws5.cell(idx, 2).fill = amber_bg
            ws5.cell(idx, 2).font = f_amber

        qac = ws5.cell(idx, 7)
        if "Fail" in t["two_step_status"]:
            qac.fill = red_bg
            qac.font = f_red
        elif "Verified" in t["two_step_status"]:
            qac.fill = green_bg
            qac.font = f_green
        elif "Đang" in t["two_step_status"] or "Chờ" in t["two_step_status"]:
            qac.fill = amber_bg
            qac.font = f_amber

    # Section B: Release & Incident Change Log below Tech table
    cl_start = 7 + len(data["tech_items"])
    ws5.cell(cl_start, 1, "PHẦN B — RELEASE & INCIDENT CHANGE LOG (ĐỐI CHIẾU BIẾN ĐỘNG PV / APPLY)").font = f_sec
    style_header_row(ws5, cl_start + 1, ["Ngày", "Loại sự kiện", "Phạm vi ảnh hưởng", "Tóm tắt sự kiện", "Tác động đo được", "Mức độ"])
    for i, ev in enumerate(data["changelog"], start=cl_start + 2):
        ws5.row_dimensions[i].height = 32
        vals = [ev["date"], ev["type"], ev["scope"], ev["summary"], ev["impact"], ev["severity"].upper()]
        for c_i, v in enumerate(vals, 1):
            c = ws5.cell(i, c_i, v)
            c.border = border
            c.font = f_bold if c_i == 1 else f_body
            c.alignment = Alignment(horizontal="center" if c_i in {1, 2, 6} else "left", vertical="center", wrap_text=True)
            if ev["severity"] == "critical" and c_i == 6:
                c.fill = red_bg
                c.font = f_red
            elif ev["severity"] == "warning" and c_i == 6:
                c.fill = amber_bg
                c.font = f_amber

    ws5.freeze_panes = "D5"
    widths5 = [11, 9, 36, 24, 12, 20, 22, 28, 42, 36]
    for i, w in enumerate(widths5, 1):
        ws5.column_dimensions[get_column_letter(i)].width = w

    # =========================================================================
    # TAB 6: 6_KPI_RECOVERY_PLAN (100% vs Backup 80% for T8–T12)
    # =========================================================================
    ws6 = wb.create_sheet("6_KPI_RECOVERY_PLAN")
    style_banner(
        ws6,
        13,
        "KẾ HOẠCH PHỤC HỒI & BACKUP KPI 5 THÁNG CUỐI (T12/2026 – T04/2027): KỊCH BẢN 100% VS BACKUP 80%",
        "Tết 2027 rơi vào 06/02/2027 — Trọng số Ramp-up thực tế: PV [13%, 15%, 20%, 27%, 25%] · Apply [15%, 16%, 19%, 26%, 24%] · Gate chốt kịch bản: 15/01/2027",
    )

    rec = data["recovery_scenarios"]
    ws6.cell(4, 1, "I. THAM SỐ NỀN & TỔNG QUAN GAP 5 THÁNG CUỐI (LIÊN KẾT TỰ ĐỘNG TỪ TAB 1)").font = f_sec
    style_header_row(ws6, 5, [
        "Kịch bản / Chuẩn đối chiếu", "Mục tiêu PV cả năm", "Lũy kế PV đã đạt (7T)", "PV còn thiếu (5T)",
        "BQ PV/tháng (5T)", "Mục tiêu Apply cả năm", "Lũy kế Apply đã đạt (7T)", "Apply còn thiếu (5T)",
        "BQ Apply/tháng (5T)", "CR trung bình cần", "Trọng số / Ghi chú",
    ])
    scen_meta = [
        ("Kịch bản 100% — Chuẩn Sheet", 78286771, 1024177, 1.0, "Mục tiêu vận hành đạt 100% sheet 2.1"),
        ("Backup 80% — Chuẩn Sheet", 78286771, 1024177, 0.8, "Ngưỡng sàn nghiệm thu nội bộ (80% Sheet)"),
        ("Kịch bản 100% — Chuẩn HĐ 2904 🔒", 85007480, 1105738, 1.0, "Mục tiêu tối đa theo phụ lục HĐ 2904"),
        ("Backup 80% — Chuẩn HĐ 2904 🔒", 85007480, 1105738, 0.8, "Ngưỡng sàn 80% tính trên số HĐ 2904"),
    ]
    for idx, (lbl, pv_base, ap_base, ratio, note_txt) in enumerate(scen_meta, start=6):
        ws6.row_dimensions[idx].height = 24
        vals = [
            lbl,
            round(pv_base * ratio),
            "='1_EXEC_DASHBOARD'!B7",
            f"=MAX(0,B{idx}-C{idx})",
            f"=D{idx}/5",
            round(ap_base * ratio),
            "='1_EXEC_DASHBOARD'!B8",
            f"=MAX(0,F{idx}-G{idx})",
            f"=H{idx}/5",
            f"=H{idx}/D{idx}",
            note_txt,
        ]
        for c_i, v in enumerate(vals, 1):
            c = ws6.cell(idx, c_i, v)
            c.border = border
            c.font = f_bold if c_i in {1, 4, 8} else f_body
            if idx % 2 == 1:
                c.fill = zebra
            if c_i in {2, 3, 4, 5, 6, 7, 8, 9}:
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right", vertical="center")
            elif c_i == 10:
                c.number_format = "0.00%"
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        if ratio == 0.8:
            ws6.cell(idx, 1).fill = amber_bg
            ws6.cell(idx, 1).font = f_amber
        else:
            ws6.cell(idx, 1).fill = blue_bg

    # Helper to render a 5-month monthly breakdown table
    def write_monthly_scenario_block(start_row: int, title_txt: str, summary_row_ref: int, fill_hdr):
        ws6.cell(start_row, 1, title_txt).font = f_sec
        hdrs = [
            "Tháng", "Kỳ", "Số ngày", "Tỷ trọng PV", "PV Cần đạt", "PV / ngày",
            "Gấp vs T11", "PV Cùng kỳ 2025", "Tỷ trọng Apply", "Apply Cần đạt",
            "Apply / ngày", "CR yêu cầu", "Trọng tâm pha thực thi",
        ]
        style_header_row(ws6, start_row + 1, hdrs)
        plan_key = {
            6: "sheet_100",
            7: "sheet_80",
            8: "contract_100",
            9: "contract_80",
        }[summary_row_ref]
        rows_data = rec["plans"][plan_key]["months"]
        for i, rm in enumerate(rows_data):
            r = start_row + 2 + i
            ws6.row_dimensions[r].height = 22
            vals = [
                rm["code"],
                rm["label"],
                rm["days"],
                rm["weight_pv_pct"] / 100,
                f"=ROUND($D${summary_row_ref}*D{r},0)",
                f"=E{r}/C{r}",
                f"=E{r}/'1_EXEC_DASHBOARD'!$D$24",
                rm["pv_yoy"],
                rm["weight_ap_pct"] / 100,
                f"=ROUND($H${summary_row_ref}*I{r},0)",
                f"=J{r}/C{r}",
                f"=J{r}/E{r}",
                rm["phase"],
            ]
            for c_i, v in enumerate(vals, 1):
                c = ws6.cell(r, c_i, v)
                c.border = border
                c.font = f_bold if c_i in {1, 5, 10} else f_body
                if r % 2 == 1:
                    c.fill = zebra
                if c_i in {3, 5, 6, 8, 10, 11}:
                    c.number_format = "#,##0"
                    c.alignment = Alignment(horizontal="right", vertical="center")
                elif c_i in {4, 9}:
                    c.number_format = "0%"
                    c.alignment = Alignment(horizontal="right", vertical="center")
                elif c_i == 7:
                    c.number_format = '0.00"x"'
                    c.alignment = Alignment(horizontal="right", vertical="center")
                elif c_i == 12:
                    c.number_format = "0.00%"
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="center" if c_i in {1, 2} else "left", vertical="center", wrap_text=True)
        # Total row
        tr = start_row + 7
        ws6.row_dimensions[tr].height = 23
        ws6.cell(tr, 1, "TỔNG 5T")
        ws6.cell(tr, 2, "T12/26–T4/27")
        ws6.cell(tr, 3, f"=SUM(C{start_row+2}:C{tr-1})").number_format = "#,##0"
        ws6.cell(tr, 4, f"=SUM(D{start_row+2}:D{tr-1})").number_format = "0%"
        ws6.cell(tr, 5, f"=SUM(E{start_row+2}:E{tr-1})").number_format = "#,##0"
        ws6.cell(tr, 6, f"=E{tr}/C{tr}").number_format = "#,##0"
        ws6.cell(tr, 7, "5 tháng")
        ws6.cell(tr, 8, f"=SUM(H{start_row+2}:H{tr-1})").number_format = "#,##0"
        ws6.cell(tr, 9, f"=SUM(I{start_row+2}:I{tr-1})").number_format = "0%"
        ws6.cell(tr, 10, f"=SUM(J{start_row+2}:J{tr-1})").number_format = "#,##0"
        ws6.cell(tr, 11, f"=J{tr}/C{tr}").number_format = "#,##0"
        ws6.cell(tr, 12, f"=J{tr}/E{tr}").number_format = "0.00%"
        ws6.cell(tr, 13, "Khớp tổng cần bù")
        for c_i in range(1, 14):
            c = ws6.cell(tr, c_i)
            c.fill = fill_hdr
            c.font = f_bold
            c.border = border

    write_monthly_scenario_block(11, "II. PHÂN BỔ THÁNG — TÌNH HUỐNG A: ĐẠT 100% (CHUẨN SHEET 78,29M PV / 1,024M APPLY)", 6, blue_bg)
    write_monthly_scenario_block(20, "III. PHÂN BỔ THÁNG — TÌNH HUỐNG B: BACKUP 80% (CHUẨN SHEET 62,63M PV / 819,3K APPLY)", 7, amber_bg)
    write_monthly_scenario_block(29, "IV. ĐỐI CHIẾU THEO CHUẨN HỢP ĐỒNG 2904 🔒 — TÌNH HUỐNG 100% (85,01M PV / 1,106M APPLY)", 8, sub_hdr)
    write_monthly_scenario_block(38, "V. ĐỐI CHIẾU THEO CHUẨN HỢP ĐỒNG 2904 🔒 — BACKUP 80% (68,01M PV / 884,6K APPLY)", 9, sub_hdr)

    # Gate & 4 Growth Engines section
    ws6.cell(47, 1, "VI. 4 ĐỘNG CƠ TĂNG TRƯỞNG & DECISION GATE NGÀY 15/01/2027").font = f_sec
    style_header_row(ws6, 48, ["Mã", "Động cơ / Tiêu chí Gate", "Phạm vi áp dụng", "Hạn chốt", "Hành động trọng tâm", "Tác động kỳ vọng"])
    r_idx = 49
    for eng in rec["engines"]:
        ws6.row_dimensions[r_idx].height = 38
        vals = [eng["id"], eng["name"], eng["scope"], eng["deadline"], eng["actions"], eng["impact"]]
        for c_i, v in enumerate(vals, 1):
            c = ws6.cell(r_idx, c_i, v)
            c.border = border
            c.font = f_bold if c_i in {1, 2} else f_body
            c.alignment = Alignment(horizontal="center" if c_i in {1, 4} else "left", vertical="center", wrap_text=True)
            if r_idx % 2 == 1:
                c.fill = zebra
        r_idx += 1
    for gc in rec["gate_criteria"]:
        ws6.row_dimensions[r_idx].height = 30
        vals = [gc["id"], gc["criterion"], "Gate 15/01/2027", gc["target_date"], f"Owner: {gc['owner']}", "Đủ 3/3 -> đánh 100% · Thiếu -> khóa Backup 80%"]
        for c_i, v in enumerate(vals, 1):
            c = ws6.cell(r_idx, c_i, v)
            c.border = border
            c.fill = amber_bg
            c.font = f_bold if c_i in {1, 2} else f_body
            c.alignment = Alignment(horizontal="center" if c_i in {1, 4} else "left", vertical="center", wrap_text=True)
        r_idx += 1

    ws6.freeze_panes = "C6"
    widths6 = [28, 18, 12, 16, 16, 14, 12, 16, 15, 16, 14, 12, 32]
    for i, w in enumerate(widths6, 1):
        ws6.column_dimensions[get_column_letter(i)].width = w

    wb.save(out_path)


def main() -> int:
    print("[1/6] Reading 2.1 RUNRATE THÁNG...")
    rr_rows = run_gsheets_read(MAIN_SHEET_ID, "'2.1 RUNRATE THÁNG'!A1:Q32")

    print("[2/6] Reading TRACKING SL CÔNG VIỆC CAM KẾT & 2. KPI...")
    tr_rows = run_gsheets_read(MAIN_SHEET_ID, "'TRACKING SL CÔNG VIỆC CAM KẾT'!A1:O20")
    kpi_rows = run_gsheets_read(MAIN_SHEET_ID, "'2. KPI'!A1:K50")

    print("[3/6] Reading 3.3 OKRs Quý III...")
    okr_rows = run_gsheets_read(MAIN_SHEET_ID, "'3.3 OKRs Quý III'!A1:K45")

    print("[4/6] Reading 4. PLAN THÁNG...")
    plan_rows = run_gsheets_read(MAIN_SHEET_ID, "'4. PLAN THÁNG'!A1:N420")

    print("[5/6] Reading Technical Checklist ưu tiên...")
    tech_rows = run_gsheets_read(TECH_SHEET_ID, "'Checklist ưu tiên'!A1:O35")

    print("[6/6] Normalizing & generating JSON / JS / Excel...")
    runrate = parse_runrate(rr_rows)
    tracking_sl = parse_tracking_sl(tr_rows)
    scope_ledger = build_scope_ledger(kpi_rows, tracking_sl)
    master_plan = parse_master_plan(plan_rows)
    tech_items = parse_tech_checklist(tech_rows)
    crv_dependencies = build_crv_dependencies(master_plan, tech_items)
    q3_okrs = parse_q3_okrs(okr_rows)
    recovery_scenarios = build_recovery_scenarios(runrate)

    data = {
        "meta": {
            "client": "CareerViet",
            "domain": "careerviet.vn",
            "contract_id": "GTV Hợp đồng SEO - CAREERVIET - 2904",
            "period": "01/05/2026 – 30/04/2027 (12 tháng · 52 tuần)",
            "current_month": "T8 (Tháng 12/2026)",
            "synced_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "today": TODAY.isoformat(),
            "main_sheet_url": f"https://docs.google.com/spreadsheets/d/{MAIN_SHEET_ID}/edit",
            "tech_sheet_url": f"https://docs.google.com/spreadsheets/d/{TECH_SHEET_ID}/edit?gid=988201818",
            "contract_financials": {
                "work_fee_vnd": 978_500_000,
                "kpi_fee_vnd": 692_189_190,
                "vat_vnd": 133_655_135,
                "total_with_vat_vnd": 1_804_344_325,
                "kpi_pv_weight": 60,
                "kpi_pv_fee_vnd": 415_313_514,
                "kpi_apply_weight": 40,
                "kpi_apply_fee_vnd": 276_875_676,
                "payment_tranches": [
                    {"tranche": "Đợt 1", "timing": "Trong 15 ngày sau ký HĐ", "amount_vnd": 541_303_298, "status": "Đã xuất HĐ / Ký"},
                    {"tranche": "Đợt 2", "timing": "Theo tiến độ GĐ1 (Q2)", "amount_vnd": 541_303_298, "status": "Cần đối chiếu bản ký"},
                    {"tranche": "Đợt 3", "timing": "Theo tiến độ GĐ2 (Q3)", "amount_vnd": 451_086_082, "status": "Chưa tới mốc"},
                    {"tranche": "Đợt 4", "timing": "Nghiệm thu cuối kỳ + KPI", "amount_vnd": 270_651_647, "status": "Chưa tới mốc"},
                ],
            },
        },
        "runrate": runrate,
        "tracking_sl": tracking_sl,
        "scope_ledger": scope_ledger,
        "crv_dependencies": crv_dependencies,
        "master_plan": master_plan,
        "q3_okrs": q3_okrs,
        "tech_items": tech_items,
        "changelog": build_changelog(),
        "decisions": build_decisions(),
        "recovery_scenarios": recovery_scenarios,
    }

    json_path = DATA_DIR / "scope-data.json"
    js_path = DATA_DIR / "scope-data.js"
    xlsx_path = BASE_DIR / "CRV_Master-Scope-Control_v1.xlsx"

    json_str = json.dumps(data, ensure_ascii=False, indent=2)
    json_path.write_text(json_str, encoding="utf-8")
    js_path.write_text(f"window.SCOPE_DATA = {json_str};\n", encoding="utf-8")
    build_excel_workbook(data, xlsx_path)

    print(f"DONE! Synced:")
    print(f"  - Scope ledger items : {len(scope_ledger)} (14 In-Scope + {len(scope_ledger)-14} Extra)")
    print(f"  - CRV dependencies   : {len(crv_dependencies)} ({sum(1 for d in crv_dependencies if d['overdue_days']>0)} overdue)")
    print(f"  - Master plan tasks  : {len(master_plan)} (T8: {sum(1 for t in master_plan if t['month_code']=='T8')})")
    print(f"  - Technical items    : {len(tech_items)} (P0: {sum(1 for t in tech_items if t['priority']=='P0')})")
    print(f"  - Excel generated    : {xlsx_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
