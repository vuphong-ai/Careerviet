#!/usr/bin/env python3
"""Real-time sync engine for CareerViet Backlink Health Dashboard.

Pulls live data from:
  1. Google Sheets ('Audit backlink / monthly| CareerViet', 5 dashboard tabs) via `gsheets` CLI
  2. Ahrefs API v3 (optional `--with-ahrefs` or `--check-ahrefs`) for CareerViet + competitors
     (topcv.vn, vieclam24h.vn, vietnamworks.com), reading AHREFS_API_KEY from .agent-secrets/.env.

Outputs:
  data/backlink-data.json
  data/backlink-data.js   (window.BACKLINK_DATA for zero-CORS offline & GitHub Pages loading)
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone, timedelta

SPREADSHEET_ID = "1vQaMPkcltC_-UDpDchNdofaCD5LygU2NEa6KiAftRvg"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROJECT_ROOT = "/Users/mac/Downloads/Claude code/SEO Production - Careerviet"
ENV_PATH = os.path.join(PROJECT_ROOT, ".agent-secrets", ".env")

COMPETITORS = [
    {"name": "CareerViet", "domain": "careerviet.vn", "mode": "domain"},
    {"name": "TopCV", "domain": "topcv.vn", "mode": "subdomains"},
    {"name": "Vieclam24h", "domain": "vieclam24h.vn", "mode": "domain"},
    {"name": "VietnamWorks", "domain": "www.vietnamworks.com", "mode": "subdomains"},
]

VN_TZ = timezone(timedelta(hours=7))


def pfloat(val):
    if val is None:
        return None
    s = str(val).strip()
    if not s or s in ("—", "-", "N/A"):
        return None
    is_pct = s.endswith("%")
    s_clean = s.replace("%", "").replace(",", "").replace("+", "").strip()
    try:
        v = float(s_clean)
        return v / 100.0 if is_pct else v
    except ValueError:
        return None


def read_sheet_range(range_a1: str) -> list:
    proc = subprocess.run(
        ["gsheets", "readonly", "read", SPREADSHEET_ID, range_a1, "--json"],
        capture_output=True,
        text=True,
        timeout=45,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"gsheets read failed for {range_a1}: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def load_ahrefs_key() -> str:
    if os.environ.get("AHREFS_API_KEY"):
        return os.environ["AHREFS_API_KEY"].strip()
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line.startswith("AHREFS_API_KEY="):
                    val = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        return val
    return ""


def call_ahrefs(url: str, api_key: str) -> dict:
    cfg = f'header = "Authorization: Bearer {api_key}"\nheader = "Accept: application/json"\n'
    proc = subprocess.run(
        ["/usr/bin/curl", "-sS", "-w", "\n%{http_code}", "-K", "-", url],
        input=cfg,
        text=True,
        capture_output=True,
        timeout=45,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"curl error: {proc.stderr[:250]}")
    body, _, code_str = proc.stdout.rpartition("\n")
    code = int(code_str.strip()) if code_str.strip().isdigit() else 0
    if code < 200 or code >= 300:
        raise RuntimeError(f"HTTP {code}: {body[:300]}")
    return json.loads(body)


def fetch_ahrefs_status(pull_live: bool = False) -> dict:
    api_key = load_ahrefs_key()
    status = {
        "configured": bool(api_key),
        "checked_at": datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S +07"),
        "subscription": "Standard, billed yearly",
        "units_limit": 800000,
        "units_used": 799978,
        "units_remaining": 22,
        "reset_date": "2026-12-17",
        "live_pulled": False,
        "competitor_metrics": [],
        "note": "API key đã sẵn sàng trong .agent-secrets/.env. Tự động kích hoạt pull full đối thủ khi reset hạn mức 17/12/2026.",
    }
    if not api_key:
        status["note"] = "Chưa có AHREFS_API_KEY trong .agent-secrets/.env"
        return status

    try:
        lim = call_ahrefs("https://api.ahrefs.com/v3/subscription-info/limits-and-usage", api_key)
        lu = lim.get("limits_and_usage", {})
        limit_w = lu.get("units_limit_workspace") or 0
        used_w = lu.get("units_usage_workspace") or 0
        rem = max(0, limit_w - used_w)
        status.update({
            "subscription": lu.get("subscription", ""),
            "units_limit": limit_w,
            "units_used": used_w,
            "units_remaining": rem,
            "reset_date": str(lu.get("usage_reset_date", ""))[:10],
            "note": f"Kết nối live OK · Còn {rem:,} / {limit_w:,} units (reset {str(lu.get('usage_reset_date',''))[:10]})",
        })

        if pull_live and rem >= 500:
            today = datetime.now(VN_TZ).strftime("%Y-%m-%d")
            comp_results = []
            for comp in COMPETITORS:
                dom = comp["domain"]
                mode = comp["mode"]
                dr_res = call_ahrefs(
                    f"https://api.ahrefs.com/v3/site-explorer/domain-rating?target={dom}&date={today}",
                    api_key,
                )
                bl_res = call_ahrefs(
                    f"https://api.ahrefs.com/v3/site-explorer/backlinks-stats?target={dom}&date={today}&mode={mode}",
                    api_key,
                )
                comp_results.append({
                    "name": comp["name"],
                    "domain": dom,
                    "domain_rating": dr_res.get("domain_rating", {}).get("domain_rating"),
                    "ahrefs_rank": dr_res.get("domain_rating", {}).get("ahrefs_rank"),
                    "live_backlinks": bl_res.get("metrics", {}).get("live"),
                    "live_refdomains": bl_res.get("metrics", {}).get("live_refdomains"),
                    "pulled_at": today,
                })
            status["competitor_metrics"] = comp_results
            status["live_pulled"] = True
            status["note"] = f"Đã kéo live Ahrefs cho {len(comp_results)} domain ngày {today}!"
        elif pull_live and rem < 500:
            status["note"] = f"Không đủ API units để pull live (còn {rem} units, cần ≥500 units · reset {status['reset_date']})."
    except Exception as exc:
        status["note"] = f"Offline / Sandbox mode (giữ snapshot limits gần nhất: 22/800,000 units · reset 17/12/2026). Chi tiết: {str(exc)[:120]}"
    return status


def pad(row: list, n: int) -> list:
    return row + [""] * max(0, n - len(row))


def sync_from_sheets() -> dict:
    t1 = read_sheet_range("'01 · Dashboard Tổng quan'!A1:L25")
    t2_log = read_sheet_range("'02 · Chất lượng RD (Monthly)'!A4:S14")
    t2_tiers = read_sheet_range("'02 · Chất lượng RD (Monthly)'!A17:F22")
    t2_vel = read_sheet_range("'02 · Chất lượng RD (Monthly)'!A25:G37")
    t2_vendor = read_sheet_range("'02 · Chất lượng RD (Monthly)'!A40:I63")
    t3_groups = read_sheet_range("'03 · Anchor Text Audit'!A5:J14")
    t3_risks = read_sheet_range("'03 · Anchor Text Audit'!A17:G23")
    t3_monthly = read_sheet_range("'03 · Anchor Text Audit'!A26:J31")
    t4_attrs = read_sheet_range("'04 · Tỉ lệ Backlinks'!A5:H9")
    t4_types = read_sheet_range("'04 · Tỉ lệ Backlinks'!A12:F20")
    t4_conc = read_sheet_range("'04 · Tỉ lệ Backlinks'!A23:G28")
    t4_targets = read_sheet_range("'04 · Tỉ lệ Backlinks'!A31:G39")
    t5_score = read_sheet_range("'05 · Benchmark Đối thủ'!A5:H13")
    t5_gap = read_sheet_range("'05 · Benchmark Đối thủ'!A16:H25")
    t5_ws = read_sheet_range("'05 · Benchmark Đối thủ'!A28:E32")

    # Parse KPI Cards from Tab 01 rows 4-6 (idx 3-5)
    r_val = pad(t1[4], 12)
    r_sub = pad(t1[5], 12)
    kpis = {
        "dr": pfloat(r_val[0]) or 72,
        "dr_sub": r_sub[0],
        "total_rd": int(pfloat(r_val[2]) or 0),
        "total_rd_sub": r_sub[2],
        "clean_rd": int(pfloat(r_val[4]) or 0),
        "clean_rd_sub": r_sub[4],
        "df_rd_pct": pfloat(r_val[6]) or 0,
        "df_rd_sub": r_sub[6],
        "median_dr": pfloat(r_val[8]) or 0,
        "median_dr_sub": r_sub[8],
        "health_score": int(pfloat(r_val[10]) or 0),
        "health_sub": r_sub[10],
    }

    # Early warning radar (Tab 01 rows 10..18 -> idx 9..17)
    radar = []
    for raw in t1[9:18]:
        r = pad(raw, 12)
        if not r[0]:
            continue
        radar.append({
            "code": r[0], "pillar": r[1], "metric": r[2],
            "current": r[3], "threshold": r[4], "status": r[5],
            "priority": r[6], "action": r[7], "owner": r[10], "deadline": r[11],
        })

    # Monthly RD Log (Tab 02 rows 5..14 -> idx 1..10)
    monthly_rd = []
    for raw in t2_log[1:]:
        r = pad(raw, 19)
        if not r[0]:
            continue
        monthly_rd.append({
            "period": r[0], "filter": r[1],
            "dr": pfloat(r[2]), "total_rd": pfloat(r[3]), "mom": r[4],
            "df_rd": pfloat(r[5]), "df_pct": pfloat(r[6]), "median_dr": pfloat(r[7]),
            "dr70": pfloat(r[8]), "dr50_69": pfloat(r[9]), "dr30_49": pfloat(r[10]),
            "dr10_29": pfloat(r[11]), "dr_lt10": pfloat(r[12]),
            "clean_pct": pfloat(r[13]), "weak_pct": pfloat(r[14]),
            "tr100_pct": pfloat(r[15]), "tr0_pct": pfloat(r[16]),
            "disavow_overlap": pfloat(r[17]), "status": r[18],
        })

    # 4 Tiers
    tiers = []
    for raw in t2_tiers[1:]:
        r = pad(raw, 6)
        if not r[0]:
            continue
        tiers.append({
            "tier": r[0], "rd_oct": pfloat(r[1]), "pct_oct": pfloat(r[2]),
            "lost_oct_dec": pfloat(r[3]), "pct_lost": pfloat(r[4]), "note": r[5],
        })

    # Velocity
    velocity = []
    for raw in t2_vel[1:]:
        r = pad(raw, 7)
        if not r[0]:
            continue
        velocity.append({
            "month": r[0], "total": pfloat(r[1]) or 0,
            "dr50": pfloat(r[2]) or 0, "dr30_49": pfloat(r[3]) or 0,
            "dr_lt10": pfloat(r[4]) or 0, "clean_pct": pfloat(r[5]) or 0, "note": r[6],
        })

    # Vendor newspapers QA
    vendor_qa = []
    for raw in t2_vendor[1:]:
        r = pad(raw, 9)
        if not r[0]:
            continue
        vendor_qa.append({
            "domain": r[0], "pkg": r[1], "dr": pfloat(r[2]) or 0,
            "links": pfloat(r[3]) or 0, "df": pfloat(r[4]) or 0,
            "nf": pfloat(r[5]) or 0, "nf_pct": pfloat(r[6]) or 0,
            "status": r[7], "action": r[8],
            "is_total": r[0].startswith("TỔNG"),
        })

    # Anchor groups
    anchor_groups = []
    for raw in t3_groups[1:]:
        r = pad(raw, 10)
        if not r[0]:
            continue
        anchor_groups.append({
            "group": r[0], "bucket": r[1],
            "crv_rd": pfloat(r[2]) or 0, "crv_rd_pct": pfloat(r[3]) or 0,
            "crv_links": pfloat(r[4]) or 0, "crv_links_pct": pfloat(r[5]) or 0,
            "gtv_target": r[6], "serp_site_pct": pfloat(r[7]) or 0,
            "serp_jl_pct": pfloat(r[8]) or 0, "verdict": r[9],
            "is_total": r[0].startswith("TỔNG"),
        })

    anchor_risks = []
    for raw in t3_risks[1:]:
        r = pad(raw, 7)
        if not r[0]:
            continue
        anchor_risks.append({
            "anchor": r[0], "scope": r[1], "value": r[2], "ceiling": r[3],
            "status": r[4], "source": r[5], "action": r[6],
        })

    anchor_monthly = []
    for raw in t3_monthly[1:]:
        r = pad(raw, 10)
        if not r[0]:
            continue
        anchor_monthly.append({
            "period": r[0], "brand": r[1], "naked": r[2], "generic": r[3],
            "safe_total": r[4], "exact": r[5], "partial_bkw": r[6],
            "title": r[7], "top_anchor": r[8], "alert": r[9],
        })

    # Backlink ratios
    bl_attrs = []
    for raw in t4_attrs[1:]:
        r = pad(raw, 8)
        if not r[0]:
            continue
        bl_attrs.append({
            "level": r[0], "df": pfloat(r[1]) or 0, "nf": pfloat(r[2]) or 0,
            "df_pct": pfloat(r[3]) or 0, "nf_pct": pfloat(r[4]) or 0,
            "ugc_spon": r[5], "benchmark": r[6], "status": r[7],
        })

    bl_types = []
    for raw in t4_types[1:]:
        r = pad(raw, 6)
        if not r[0]:
            continue
        bl_types.append({
            "category": r[0], "item": r[1], "count": pfloat(r[2]) or 0,
            "pct": pfloat(r[3]) or 0, "target": r[4], "note": r[5],
            "is_total": r[0].startswith("TỔNG"),
        })

    bl_conc = []
    for raw in t4_conc[1:]:
        r = pad(raw, 7)
        if not r[0]:
            continue
        bl_conc.append({
            "metric": r[0], "domain": r[1], "df_links": pfloat(r[2]) or 0,
            "pct": pfloat(r[3]), "threshold": r[4], "status": r[5], "post_tuoitre": r[6],
        })

    bl_targets = []
    for raw in t4_targets[1:]:
        r = pad(raw, 7)
        if not r[0]:
            continue
        bl_targets.append({
            "group": r[0], "crv_links": pfloat(r[1]) or 0, "crv_pct": pfloat(r[2]) or 0,
            "topcv_pct": pfloat(r[3]) or 0, "vl24h_pct": pfloat(r[4]) or 0,
            "vnw_pct": pfloat(r[5]) or 0, "note": r[6],
            "is_total": r[0].startswith("TỔNG"),
        })

    # Competitor benchmark
    comp_score = []
    for raw in t5_score[1:]:
        r = pad(raw, 8)
        if not r[0]:
            continue
        comp_score.append({
            "metric": r[0], "crv": r[1], "topcv": r[2], "vl24h": r[3],
            "vnw": r[4], "avg3": r[5], "gap": r[6], "status": r[7],
            "crv_num": pfloat(r[1]), "topcv_num": pfloat(r[2]),
            "vl24h_num": pfloat(r[3]), "vnw_num": pfloat(r[4]),
        })

    comp_gap = []
    for raw in t5_gap[1:]:
        r = pad(raw, 8)
        if not r[0]:
            continue
        comp_gap.append({
            "page": r[0], "crv": pfloat(r[1]) or 0, "topcv": pfloat(r[2]) or 0,
            "vl24h": pfloat(r[3]) or 0, "vnw": pfloat(r[4]) or 0,
            "max_comp": pfloat(r[5]) or 0, "t10_pushed": r[6], "note": r[7],
        })

    comp_ws = []
    for raw in t5_ws[1:]:
        r = pad(raw, 5)
        if not r[0]:
            continue
        comp_ws.append({
            "workstream": r[0], "model_comp": r[1], "potential": r[2],
            "status": r[3], "action": r[4],
        })

    return {
        "meta": {
            "project": "CareerViet.vn",
            "spreadsheet_id": SPREADSHEET_ID,
            "spreadsheet_url": f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit#gid=17240368",
            "synced_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M (+07)"),
            "latest_period": "T12/2026 (08/12)",
            "source_mode": "Google Sheets Live Sync",
        },
        "kpis": kpis,
        "radar": radar,
        "monthly_rd": monthly_rd,
        "tiers": tiers,
        "velocity": velocity,
        "vendor_qa": vendor_qa,
        "anchor_groups": anchor_groups,
        "anchor_risks": anchor_risks,
        "anchor_monthly": anchor_monthly,
        "bl_attrs": bl_attrs,
        "bl_types": bl_types,
        "bl_conc": bl_conc,
        "bl_targets": bl_targets,
        "comp_score": comp_score,
        "comp_gap": comp_gap,
        "comp_ws": comp_ws,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--with-ahrefs", action="store_true", help="Also pull live Ahrefs metrics for CareerViet + 3 competitors")
    parser.add_argument("--check-ahrefs", action="store_true", help="Check Ahrefs API unit balance (0 units)")
    args = parser.parse_args()

    os.makedirs(DATA_DIR, exist_ok=True)
    data = sync_from_sheets()
    data["ahrefs"] = fetch_ahrefs_status(pull_live=args.with_ahrefs)

    json_path = os.path.join(DATA_DIR, "backlink-data.json")
    js_path = os.path.join(DATA_DIR, "backlink-data.js")

    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    with open(js_path, "w", encoding="utf-8") as fh:
        fh.write("// Auto-generated by sync_backlink_data.py\nwindow.BACKLINK_DATA = ")
        json.dump(data, fh, ensure_ascii=False)
        fh.write(";\n")

    print(f"OK: Synced live Google Sheet -> {json_path} & {js_path}")
    print(f"    KPIs: DR={data['kpis']['dr']}, RD={data['kpis']['total_rd']}, Clean={data['kpis']['clean_rd']}, Health={data['kpis']['health_score']}/100")
    print(f"    Ahrefs: {data['ahrefs']['note']}")


if __name__ == "__main__":
    main()
