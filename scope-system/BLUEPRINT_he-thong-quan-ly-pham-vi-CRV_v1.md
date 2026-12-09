---
client: "CareerViet"
hop_dong: "GTV Hợp đồng SEO - CAREERVIET - 2904"
ky_du_an: "01/05/2026 – 30/04/2027 (12 tháng · 52 tuần)"
version: "v1.0"
created: "2026-12-09"
status: "ready"
owner: "SEO Lead Project / Account Manager (GTV)"
sources:
  main_sheet: "https://docs.google.com/spreadsheets/d/1kB8vIGUPpkjsE7Cy1WlebFceQMlOSodHUSezYWyeeXY"
  technical_sheet: "https://docs.google.com/spreadsheets/d/1QDzC1j31eB4XRIPGDtFLKe_rCVBAgMGiX5NX-F8Q51M"
---

# BLUEPRINT HỆ THỐNG QUẢN LÝ PHẠM VI HỢP ĐỒNG SEO — CAREERVIET

> **Mục tiêu:** Chuyển đổi dự án Enterprise SEO quy mô lớn (12 tháng · 1,804 tỷ VND · hàng trăm nghìn URL · phối hợp chặt với team Dev/Product in-house của CareerViet) từ mô hình theo dõi phân tán trên 32 tab rời rạc sang một **Hệ thống Kiểm soát Phạm vi & Rủi ro Hợp đồng (Scope Governance System)** tập trung, có đồng bộ real-time và tách bạch rõ 2 chế độ **Internal Mode** (nội bộ GTV) ↔ **Client Mode** (trình bày C-level CareerViet).

---

## 1. Kiến trúc tổng thể (2 Tầng: Nhập liệu chuẩn hóa + Điều hành real-time)

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TẦNG NGUỒN DỮ LIỆU THỰC THI (Google Sheets đang chạy real-time)        │
│  • Sheet chính (1kB8vI…): 2. KPI · 2.1 Runrate · Tracking SL ·          │
│    3.3 OKRs Q3 · 4. Plan Tháng · 1. Việc cần phối hợp                   │
│  • Sheet Technical (1QDzC1…): Checklist ưu tiên (20 lỗi P0/P1/P2 + QA)  │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │  gsheets CLI (readonly)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  TẦNG CHUẨN HÓA & ĐỒNG BỘ (sync_scope_data.py)                          │
│  • Parse & chuẩn hóa 14 hạng mục HĐ (M01–M14) + Extra/CR                │
│  • Tự động tính Run-rate lũy kế, Gap 5 tháng cuối, số ngày quá hạn SLA  │
│  • Tách trạng thái 2 lớp: Dev Done ≠ GTV Live Verified                  │
│  • Sinh: data/scope-data.json + data/scope-data.js + Master Excel .xlsx │
└───────────────────┬─────────────────────────────────┬───────────────────┘
                    ▼                                 ▼
┌───────────────────────────────────┐ ┌───────────────────────────────────┐
│ TẦNG ĐIỀU HÀNH (Web Dashboard)    │ │ TẦNG NHẬP LIỆU CHUẨN (Google Sheet│
│ • Internal Mode ↔ Client Mode     │ │ CRV_Master-Scope-Control_v1.xlsx) │
│ • 5 phân hệ quản trị + 1-click    │ │ • 5 tab phẳng, có công thức &     │
│   Sync từ Google Sheet            │ │   dropdown validation             │
│ • Xuất báo cáo/CSV họp tuần & C-lv│ │ • Dùng làm Single Source of Truth │
└───────────────────────────────────┘ └───────────────────────────────────┘
```

### Nguyên tắc bảo mật dữ liệu (2 chế độ hiển thị)
- **Internal Mode (Nội bộ GTV):** Hiển thị đầy đủ giá trị hợp đồng (`1.804.344.325đ`), bảng đơn giá 14 hạng mục nguyên liệu (`978,5 triệu`), gói phí KPI (`692,19 triệu`), lịch 4 đợt thanh toán, chênh lệch 2 bộ số KPI (`78,29M` vs `85,01M`), và phân loại `In-Scope` vs `Extra/CR` để kiểm soát margin.
- **Client Mode (An toàn họp khách / C-level):** Tự động ẩn 100% thông tin tiền tệ, đơn giá, giá trị hợp đồng, tỷ lệ chi phí và ghi chú nội bộ GTV — chỉ giữ lại **KPI Run-rate, % hoàn thành đầu mục cam kết, Blocker chờ CRV xử lý, Technical QA và Quyết định cần C-level chốt**.

---

## 2. Thiết kế Schema 5 Phân hệ Chuẩn hóa (Google Sheet + Web Dashboard)

### Phân hệ 1: `1_EXEC_DASHBOARD` (Executive Control View)
Mục đích: 1 màn hình duy nhất cho SEO Lead, Account và C-level nắm toàn cảnh trong 2 phút.
- **Khối A — Tiến độ thời gian & KPI Run-rate:**
  - Time run-rate (`7/12 tháng = 58,3%`), KPI Run-rate lũy kế PV (`85,4%`) & Apply (`87,0%`), Gap cần bù 5 tháng cuối (T12/2026 – T4/2027).
  - Cảnh báo chênh lệch số liệu giữa Kế hoạch vận hành (`78.286.771 PV` / `1.024.177 Apply`) và Cam kết HĐ (`85.007.480 PV` / `1.105.738 Apply`) *(chỉ hiện ở Internal Mode)*.
- **Khối B — Sức khỏe Phạm vi Hợp đồng (14 hạng mục M01–M14):**
  - Tổng số hạng mục: Đã hoàn thành / Đang thực hiện / Chưa cập nhật hoặc Chậm / Hạng mục Extra ngoài HĐ.
- **Khối C — Top Blocker phía CRV ảnh hưởng KPI:**
  - Tự động kéo danh sách ticket quá hạn SLA hoặc P0 đang bị chặn từ Phân hệ 3 & Phân hệ 5.
- **Khối D — Quyết định cần chốt tuần/tháng này (Decision Log):**
  - Tối đa 3–5 quyết định rõ *Người chốt (PO / Dev Lead / COO CRV)* và *Hạn chốt*.

---

### Phân hệ 2: `2_SCOPE_LEDGER` (Sổ cái Phạm vi Hợp đồng — 14 Hạng mục Nguyên liệu & Extra)
Mục đích: Thay thế tab `TRACKING SL CÔNG VIỆC CAM KẾT` bị thiếu dòng và ngưng cập nhật từ T6.

| Cột | Kiểu dữ liệu / Quy ước | Ý nghĩa |
|---|---|---|
| `Mã HĐ` | `M01`–`M14`, `KPI-1`, `KPI-2`, `EX01`+ | Khóa chính liên kết mọi task ở Master Plan về đúng điều khoản HĐ |
| `Phân loại phạm vi` | Dropdown: `In-Scope (HĐ)` · `KPI Cam kết` · `Extra / Bonus` · `Change Request (CR)` | Tách bạch việc trong HĐ với việc làm thêm để kiểm soát công/ngân sách |
| `Nhóm công việc` | `Strategy` · `Audit` · `UX/UI` · `Content` · `Onpage` · `Offpage` · `KPI` | Nhóm theo mảng chuyên môn |
| `Hạng mục` | Text chuẩn theo `2. KPI` | Tên hạng mục khớp Bảng nguyên liệu |
| `Đơn vị tính` | `Gói` · `Bài viết` · `URL` · `Link` · `Unique Ref.Domain` | Đơn vị đo sản lượng |
| `SL Cam kết` | Number | Khối lượng ký trong HĐ |
| `SL Thực tế (GTV giao)` | Number | Khối lượng team đã sản xuất/bàn giao |
| `SL Nghiệm thu (CRV ký)` | Number | Khối lượng khách hàng đã duyệt/nghiệm thu |
| `% Hoàn thành` | Formula: `=IF(F>0, G/F, 0)` | Tiến độ thực hiện |
| `Còn lại` | Formula: `=MAX(0, F-G)` | Phần tồn cần đóng trước cuối kỳ |
| `Đơn giá (VND)` 🔒 | Currency *(Ẩn ở Client Mode)* | Theo Bảng nguyên liệu `2. KPI` |
| `Thành tiền (VND)` 🔒 | Currency *(Ẩn ở Client Mode)* | Tổng `978.500.000đ` (công việc) + `692.189.190đ` (KPI) |
| `Trạng thái` | `Hoàn thành` · `Đang triển khai` · `Chậm / Thiếu tracking` · `Chưa bắt đầu` | Trạng thái tổng |
| `Ghi chú & Bằng chứng` | Link file/sheet nguồn | Truy vết trực tiếp khi ký BBNT |

---

### Phân hệ 3: `3_CRV_DEPENDENCIES` (Client Dependency & SLA Tracker)
Mục đích: Hồi sinh và chuẩn hóa tab `1. VIỆC CẦN PHỐI HỢP` thành công cụ khóa rủi ro phụ thuộc phía khách hàng.

| Cột | Kiểu dữ liệu / Quy ước | Ý nghĩa |
|---|---|---|
| `Mã Blocker` | `DEP-01`, `DEP-02`… | Mã định danh dùng trong biên bản họp & email escalate |
| `Priority` | `P0 - Critical` · `P1 - High` · `P2 - Medium` | Thứ tự ưu tiên tác động KPI |
| `Mảng` | `Technical` · `UX/UI` · `Product` · `Content Approval` · `Data/Access` | Phân loại nhóm đầu việc |
| `Đầu việc cần CRV phối hợp` | Text ngắn gọn, rõ đầu ra | Mô tả cụ thể |
| `Đội phụ trách phía CRV` | `Dev CRV` · `Product CRV` · `Marketing/Content CRV` · `PO / C-level` | Rõ người/nhóm chịu trách nhiệm |
| `PIC theo dõi (GTV)` | `Huy` · `Phong` · `Khôi` · `Tuấn` · `Duy` | Đầu mối bám sát phía GTV |
| `Ngày GTV bàn giao` | `YYYY-MM-DD` | Mốc bắt đầu tính SLA |
| `Deadline cam kết` | `YYYY-MM-DD` | Mốc hẹn hoàn thành |
| `Ngày quá hạn SLA` | Formula: `=IF(AND(K<>"Live Verified", TODAY()>H), TODAY()-H, 0)` | Tự động nhảy số ngày trễ |
| `Trạng thái 2 lớp` | `Pending CRV` · `CRV Đang làm` · `Dev Done - Chờ GTV QA` · `QA Fail - Cần sửa lại` · `Live Verified` · `Blocked` | **Luật cứng:** Dev báo xong chỉ lên `Dev Done - Chờ GTV QA`; GTV kiểm production đạt mới được `Live Verified` |
| `Tác động KPI nếu trễ` | Mô tả tác động PV / Apply / Ranking | Làm rõ lý do cần ưu tiên khi trình C-level |
| `Link Ticket / Spec` | URL Sheet / Figma / Autotask `JSK-xx` | Truy cập tức thì |

**Quy tắc Escalation SLA (Đề xuất áp dụng ngay từ T12/2026):**
- **P0 quá hạn > 3 ngày làm việc** hoặc **QA Fail lần 2:** Account & SEO Lead gửi tổng hợp thẳng lên **PO / Head of Product & Anh Phúc Anh**.
- **P0 quá hạn > 7 ngày** hoặc **P1 quá hạn > 14 ngày** (ảnh hưởng trực tiếp KPI tháng): Ghi nhận vào **Dependency Impact Log** trong Monthly Executive Deck trình **Giám đốc vận hành (C-level)** để chốt lại timeline hoặc điều chỉnh mốc KPI tương ứng.

---

### Phân hệ 4: `4_MASTER_PLAN` (Master Plan Chuẩn hóa — Thay bảng nối tiếp `4. PLAN THÁNG`)
Mục đích: Chuyển bảng text >300 dòng thành cơ sở dữ liệu phẳng, lọc được trong 1 giây theo Tháng / Owner / Mã HĐ / Trạng thái.

| Cột | Quy ước |
|---|---|
| `Mã Task` | `T08-001` (Tháng dự án + STT) |
| `Tháng` | `T7 (11/2026)` · `T8 (12/2026)` · `T9 (01/2027)`… |
| `Mục tiêu (OKR)` | `O1 - Khôi phục Ranking JL` · `O2 - Thúc đẩy Pageview` · `O3 - Thúc đẩy Applythanks` · `O4 - Thúc đẩy DR` |
| `Mã HĐ` | Map bắt buộc về `M01–M14` hoặc `EX01+` (không để task mồ côi phạm vi) |
| `Hạng mục` | `Technical` · `Audit Content` · `Onpage` · `Internal Link` · `UX/UI` · `Tool/CV` · `Offpage` · `Google Jobs` |
| `Chi tiết công việc` | Nội dung triển khai |
| `Owner Team` | `GTV` · `CRV` · `GTV + CRV` |
| `PIC` / `Support` | Tên cụ thể |
| `Priority` | `P0` · `P1` · `P2` |
| `Start` / `Deadline` | Chuẩn `YYYY-MM-DD` |
| `Status chuẩn` | `Chưa bắt đầu` · `Đang làm` · `Chậm` · `Chờ QA` · `QA Fail` · `Done / Verified` · `Tạm ngưng` |
| `Ghi chú & Link` | Ghi chú tiến độ + URL tài liệu |

---

### Phân hệ 5: `5_TECH_QA_CHANGELOG` (Theo dõi 20 lỗi Technical & Release Change Log)
Mục đích: Kết nối trực tiếp bảng **Checklist ưu tiên** (`1QDzC1j…`) với **Nhật ký Release / Google Update** để giải thích tức thì mọi cú tăng/giảm PV & Apply.
- **Phần A — Technical QA Board (20 lỗi P0/P1/P2):** Đồng bộ trực tiếp từ sheet `1QDzC1j…` (mã lỗi, Priority, nhóm trang, trạng thái Dev, link Autotask `JSK-xx`, kết quả GTV Fact-check production gần nhất).
- **Phần B — Release & Incident Change Log:** Ghi nhận theo trục thời gian các mốc biến động lớn (VD: Golive 02–05/10 làm rớt `/viec-lam-tuong-tu/`, Rollback 19/11, Google Core Update T11–T12, Deploy P0 ngày 04/12…).

---

## 3. Nhịp vận hành quản trị phạm vi (Governance Cadence)

| Nhịp | Ai chủ trì | Đầu ra bắt buộc (Trên hệ thống) | Thời lượng |
|---|---|---|---|
| **Mỗi Thứ 2 & Thứ 5** | SEO Lead (Huy/Phong) | Bấm **Sync Google Sheet** → Rà `3_CRV_DEPENDENCIES` (ticket quá hạn SLA) & `5_TECH_QA_CHANGELOG` (QA trong ≤7 ngày sau khi Dev báo deploy). | 15 phút |
| **Họp tuần (Thứ 4/5)** | Account + SEO Lead + Đầu mối CRV | Mở **Client Mode** → Đi qua đúng 3 mục: (1) Run-rate tuần, (2) Top Blocker P0/P1 quá hạn phía CRV, (3) Chốt deadline tuần tới. | 30 phút |
| **Ngày 28–30 hàng tháng** | Account + SEO Lead | Cập nhật `2_SCOPE_LEDGER` (khóa sản lượng tháng, tách `In-Scope` vs `Extra`), đối chiếu BBNT tháng, chuẩn bị **Deck C-level 6–7 slide** từ `Executive Control View`. | 60 phút |
| **Cuối quý (T3/T6/T9/T12)** | SEO Director + Account + C-level CRV | Chấm điểm OKR quý, rà soát cân đối ngân sách/margin theo 14 hạng mục, chốt phạm vi & ưu tiên quý tiếp theo (hoặc ký phụ lục CR nếu phát sinh). | 90 phút |

---

## 4. Các việc cần chốt ngay trong tuần này (09–13/12/2026) để khóa sạch phạm vi
1. **Chốt 1 bộ số KPI duy nhất** giữa bảng phân bổ tháng (`78,29M PV` / `1,024M Apply`) và bảng cam kết HĐ (`85,01M PV` / `1,106M Apply`) — cập nhật đồng nhất cả `2. KPI`, `Phúc Anh Track` (thiếu T12 & sai đơn vị `sessions`) và `00-client-context/kpi-commitments.md`.
2. **Điền bù sản lượng T7–T8** cho `TRACKING SL CÔNG VIỆC CAM KẾT` (Content, Onpage, Unique Ref.Domain hiện đang trống từ sau T6).
3. **Chốt danh mục Extra/Out-of-Scope** (Site vệ tinh + API job, 250 Social profile, 3 bộ GGS, gói Textlink sidebar 2.400 link/tháng) để ghi nhận công sức đầu tư vượt cam kết của GTV.
4. **Escalate 4 lỗi Technical P0 + 5 Blocker quá hạn phía CRV** (HTML >2MB còn 83/100 URL vượt ngưỡng, phân trang trỏ sai URL, quận/huyện thiếu link HTML máy chủ, mở cấu trúc ngành quá hạn từ 13/11, duyệt UI Tạo CV quá hạn 08/12, Form đăng tin NTD quá hạn 20/11).
