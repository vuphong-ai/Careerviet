# CareerViet SEO — Scope Governance & T12/2026–T04/2027 Recovery System

> **Private Repository** — Quản trị phạm vi hợp đồng SEO CareerViet (kỳ 01/05/2026 – 30/04/2027) và kế hoạch phục hồi KPI 5 tháng cuối (12/2026 – 04/2027).

## Cấu trúc thư mục

- `slides/CRV_chien-luoc-va-ke-hoach-T12-T4_v1.html` — **Slide Deck HTML độc lập (6 slide 16:9)** có nút gạt **Nội bộ Team ↔ Slide Khách hàng**, **Mục tiêu 100% ↔ Backup 80%**, xuất PDF 16:9 và copy text từng slide.
- `strategy/CRV_chien-luoc-phuc-hoi-kpi-T12-T4_v1.md` — Tài liệu chiến lược 5 tháng cuối (4 động cơ tăng trưởng, Decision Gate 15/01/2027, lộ trình 3 pha).
- `scope-system/` — Hệ thống Quản lý Phạm vi Hợp đồng đầy đủ:
  - `web/index.html` (+ `app.js`, `styles.css`): Web Dashboard 6 tab với nút gạt **Internal Mode ↔ Client Mode** & **Sync Google Sheet**.
  - `CRV_Master-Scope-Control_v1.xlsx`: Workbook chuẩn hóa 6 tab (441 công thức tự động).
  - `BLUEPRINT_he-thong-quan-ly-pham-vi-CRV_v1.md`: Bản thiết kế kiến trúc & quy trình vận hành SLA.
  - `sync_scope_data.py` & `serve.py`: Script đồng bộ real-time từ Google Sheets và local server.
  - `data/scope-data.json` & `data/scope-data.js`: Snapshot dữ liệu đã chuẩn hóa.
