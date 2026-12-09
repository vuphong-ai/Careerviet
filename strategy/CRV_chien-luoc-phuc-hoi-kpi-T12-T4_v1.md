---
client: "CareerViet"
hop_dong: "GTV Hợp đồng SEO - CAREERVIET - 2904"
ky_phuc_hoi: "5 tháng cuối: T8 (12/2026) – T12 (04/2027)"
created: "2026-12-09"
status: "draft — trình Lead duyệt chốt bộ số vận hành"
sources:
  - "09-reporting / 2.1 RUNRATE THÁNG (số thực tế T5–T11/2026)"
  - "00-client-context/kpi-commitments.md (số HĐ 2904)"
  - "3.1b Chiến lược GĐ2 - Quý III & 3.3 OKRs Quý III"
  - "03-audits/technical/ (kết quả QA build 04/12/2026)"
---

# CHIẾN LƯỢC PHỤC HỒI & BACKUP KPI 5 THÁNG CUỐI (12/2026 – 04/2027)

## 1. Hiện trạng gốc (Lũy kế 7 tháng T5–T11/2026) & Cảnh báo nền số

| Chỉ số | Lũy kế thực tế 7T (T5–T11) | Thực tế T11/2026 (Đáy) | Tổng năm theo Sheet `2.1` | Tổng năm theo HĐ `2904` |
|---|---|---|---|---|
| **Organic Pageview** | **34.241.279** | 3.111.277 (~103,7K/ngày) | 78.286.771 (đạt 43,7%) | 85.007.480 (đạt 40,3%) |
| **Apply CV (ApplyThanks)** | **501.281** | 55.833 (~1.861/ngày) | 1.024.177 (đạt 48,9%) | 1.105.738 (đạt 45,3%) |
| **Tỷ lệ chuyển đổi (CR)** | **1,46%** | **1,79%** (YoY Apply +6,4%) | ~1,31% | ~1,30% |

**3 sự thật cốt lõi chi phối toàn bộ chiến lược 5 tháng cuối:**
1. **Apply CV đang giữ nhịp khỏe hơn Pageview rất nhiều:** T11/2026 PV tụt về `41,8%` KH (`−46%` YoY), nhưng Apply đạt `58,3%` KH và vẫn **tăng `+6,36%` YoY** nhờ CR tăng từ `1,3%` lên `1,79%`. Điều này nghĩa là **Pageview mới là nút thắt sinh tử**; nếu kéo được PV về quỹ đạo và giữ CR ≥ `1,5%`, Apply sẽ về đích thuận lợi hơn.
2. **Mùa vụ Tết Đinh Mùi 2027 (Mùng 1 Tết = 06/02/2027, sớm hơn 2026 là 11 ngày):**
   - **T12/2026:** Còn vướng Technical P0 (đặc biệt lỗi #1 HTML >2MB & #19 trang 0 tin), không thể ép nhảy số ngay lên 8–9M PV.
   - **T01/2027:** Cận Tết, nhu cầu tìm việc giảm tự nhiên nửa cuối tháng (nhưng nhu cầu Lương/Thưởng/Thuế/Thời vụ/CV tăng).
   - **T02 – T04/2027:** Sóng tuyển dụng sau Tết bùng nổ từ tuần 2 tháng 2 (`~12/02/2027`) đến hết tháng 4 — đây là **3 tháng thu hoạch chính** quyết định thành bại hợp đồng.
3. **Phải dùng lộ trình tăng trưởng thực tế (Ramp-up Curve):** Thay vì chia theo tỷ trọng sheet cũ (đòi T12 tăng gần gấp 3 lần T11), ta phân bổ sản lượng cần bù 5 tháng theo nhịp hồi phục kỹ thuật + mùa vụ Tết:
   - **Trọng số PV (5 tháng):** T12 `13%` → T1 `15%` → T2 `20%` → T3 `27%` → T4 `25%`
   - **Trọng số Apply (5 tháng):** T12 `15%` → T1 `16%` → T2 `19%` → T3 `26%` → T4 `24%`

---

## 2. Phân bổ KPI từng tháng cho 2 Tình huống (100% và 80%)

> Do trong hệ thống đang tồn tại song song 2 mốc tổng năm (**Sheet vận hành `78,29M / 1,024M`** và **Bản trích HĐ `85,01M / 1,106M`**), bảng dưới trình bày **cả 2 mốc** để Lead chốt đúng chuẩn khi giao KPI cho team.

### Tình huống A — Đạt đủ 100% KPI (Mục tiêu Stretch / Toàn vẹn phí KPI)

**1. Theo chuẩn Sheet vận hành (`78.286.771 PV` / `1.024.177 Apply`) → 5 tháng cần bù: `44.045.492 PV` (~8,81M/tháng) & `522.896 Apply` (~104,6K/tháng)**

| Tháng | PV mục tiêu mới | PV/ngày | Tăng vs T11 | Apply mục tiêu mới | Apply/ngày | CR yêu cầu |
|---|---|---|---|---|---|---|
| **T8 (12/2026)** | **5.725.914** | 184.707 | 1,84x | **78.434** | 2.530 | 1,37% |
| **T9 (01/2027)** | **6.606.824** | 213.123 | 2,12x | **83.663** | 2.699 | 1,27% |
| **T10 (02/2027)** | **8.809.098** | 314.611 | 2,83x | **99.350** | 3.548 | 1,13% |
| **T11 (03/2027)** | **11.892.283** | 383.622 | 3,82x | **135.953** | 4.386 | 1,14% |
| **T12 (04/2027)** | **11.011.373** | 367.046 | 3,54x | **125.496** | 4.183 | 1,14% |

**2. Theo chuẩn HĐ 2904 (`85.007.480 PV` / `1.105.738 Apply`) → 5 tháng cần bù: `50.766.201 PV` (~10,15M/tháng) & `604.457 Apply` (~120,9K/tháng)**

| Tháng | PV mục tiêu mới | PV/ngày | Tăng vs T11 | Apply mục tiêu mới | Apply/ngày | CR yêu cầu |
|---|---|---|---|---|---|---|
| **T8 (12/2026)** | **6.599.606** | 212.891 | 2,12x | **90.669** | 2.925 | 1,37% |
| **T9 (01/2027)** | **7.614.930** | 245.643 | 2,45x | **96.713** | 3.120 | 1,27% |
| **T10 (02/2027)** | **10.153.240** | 362.616 | 3,26x | **114.847** | 4.102 | 1,13% |
| **T11 (03/2027)** | **13.706.874** | 442.157 | 4,41x | **157.159** | 5.070 | 1,15% |
| **T12 (04/2027)** | **12.691.551** | 423.052 | 4,08x | **145.069** | 4.836 | 1,14% |

---

### Tình huống B — Đạt tối thiểu 80% KPI (Ngưỡng Sàn Nghiệm thu Nội bộ)

**1. Theo chuẩn Sheet (`62.629.417 PV` / `819.342 Apply`) → 5 tháng cần bù: `28.388.138 PV` (~5,68M/tháng) & `318.061 Apply` (~63,6K/tháng)**

| Tháng | PV mục tiêu 80% | PV/ngày | Tăng vs T11 | Apply mục tiêu 80% | Apply/ngày | CR yêu cầu |
|---|---|---|---|---|---|---|
| **T8 (12/2026)** | **3.690.458** | 119.047 | 1,19x | **47.709** | 1.539 | 1,29% |
| **T9 (01/2027)** | **4.258.221** | 137.362 | 1,37x | **50.890** | 1.642 | 1,20% |
| **T10 (02/2027)** | **5.677.628** | 202.772 | 1,82x | **60.432** | 2.158 | 1,06% |
| **T11 (03/2027)** | **7.664.797** | 247.252 | 2,46x | **82.696** | 2.668 | 1,08% |
| **T12 (04/2027)** | **7.097.034** | 236.568 | 2,28x | **76.334** | 2.544 | 1,08% |

**2. Theo chuẩn HĐ 2904 (`68.005.984 PV` / `884.590 Apply`) → 5 tháng cần bù: `33.764.705 PV` (~6,75M/tháng) & `383.309 Apply` (~76,7K/tháng)**

| Tháng | PV mục tiêu 80% | PV/ngày | Tăng vs T11 | Apply mục tiêu 80% | Apply/ngày | CR yêu cầu |
|---|---|---|---|---|---|---|
| **T8 (12/2026)** | **4.389.412** | 141.594 | 1,41x | **57.496** | 1.855 | 1,31% |
| **T9 (01/2027)** | **5.064.706** | 163.378 | 1,63x | **61.329** | 1.978 | 1,21% |
| **T10 (02/2027)** | **6.752.941** | 241.176 | 2,17x | **72.829** | 2.601 | 1,08% |
| **T11 (03/2027)** | **9.116.470** | 294.080 | 2,93x | **99.660** | 3.215 | 1,09% |
| **T12 (04/2027)** | **8.441.176** | 281.373 | 2,71x | **91.995** | 3.067 | 1,09% |

---

## 3. Chiến lược Đạt KPI: 4 Động cơ Tăng trưởng & Phân tách Tác động

Để không rơi vào tình trạng "làm dàn trải không ra số", mọi nguồn lực trong 5 tháng cuối phải quy về **4 động cơ đo được trực tiếp tác động lên PV & Apply**:

### Động cơ 1 — Mở khóa Technical P0 & Khôi phục Nền Job Listing (Bắt buộc cho cả 80% & 100%)
*Tác động kỳ vọng: Đưa PV cụm Job Listing từ đáy T11 (~1,4–1,6M) về lại vùng T7–T9 (2,7–3,0M) rồi bứt lên 4,5–5,5M vào T3/2027.*
1. **Dứt điểm 2 lỗi P0 trước 20/12/2026:**
   - **Lỗi #1 (HTML <2MB):** Cắt bỏ 919KB bảng dịch `next-intl` và 300KB bài tool khỏi Job Listing & Job Detail để Googlebot không cắt mất 8–21 tin cuối và khối phân trang.
   - **Lỗi #19 (Trang 0 tin mở index sau rollback 19/11) + Quy tắc việc làm tương tự:** Khóa index trang rác, đảm bảo trang tương tự tải nhanh & trả đủ job liên quan.
2. **Đóng sạch trùng lặp URL (Canonical / 301 / Dynamic Link):**
   - Dev 301 URL có dấu, chữ hoa; chốt luật URL công ty (`-p` vs `-k`); sửa 1.119 cặp URL sai trên tool Dynamic Link Insertion.
3. **Đẩy lại sóng Ranking T12–T1 (sau khi P0 live):**
   - Tập trung 180 bài Audit/viết mới URL mất click nhiều nhất + **Textlink Sidebar (~2.400 link/tháng)** + Backlink báo PR & Site vệ tinh API job trỏ đúng vào **URL chính đã chốt** (4 ngành Apply cao: Kế toán, Marketing, Ngân hàng, Sales + Location trọng điểm).

### Động cơ 2 — Tăng "Pageviews / Session" & Giữ chân Người tìm việc (Đòn bẩy nhân đôi PV mà không cần thêm Click)
*Lý do sống còn: T10–T11 lượt xem/phiên rớt từ `7,4 → 7,0`, trong khi chỉ cần tăng từ `7,0 → 8,0` (+14%) là đã tự cộng thêm **+500K–900K PV/tháng**.*
1. **Sửa khối "Việc làm đề xuất / Việc làm liên quan"** trên Job Listing, Job Detail và trang Job Expired (`301/410` gợi ý job cùng ngành/tỉnh).
2. **Đặt gợi ý job liên quan ngay trên trang `Ứng tuyển thành công` (`/applythanks/`)**: Khi ứng viên vừa nộp 1 job, gợi ý ngay 5–10 job cùng ngành/tỉnh để kích thích xem tiếp & apply thêm (1 ứng viên nộp 2–3 job).
3. **Golive 11 Template Job Detail + Hub "Tất cả việc làm" + Job Card (kinh nghiệm, phúc lợi)** để tăng tương tác lướt tin trước mùa Tết.

### Động cơ 3 — Đòn bẩy Chuyển đổi (CR) để Bảo vệ & Vượt KPI Apply CV
*Nếu giữ được CR ở vùng `1,55% – 1,80%` (như T10–T11), chỉ cần đạt 80% PV là đã tiệm cận 95–100% Apply:*
1. **Contextual Bridge Widget (Blog → JL/JD):** Sửa xong UTM + kích thước widget, phủ rộng toàn bộ bài Blog traffic cao & trang Tool/CV.
2. **Google Jobs (`≥20.000 URL hợp lệ/ngày` & `≥3.000–5.000 Apply/tháng`):** Duy trì audit Schema `JobPosting` ngày 05 hàng tháng + chốt form đăng tin NTD (bắt buộc/gợi ý điền Lương, Khu vực, Hình thức).
3. **Landing Thời vụ / Part-time Tết & Sau Tết (T12–T2):** Gom cụm nhu cầu ngắn hạn có tỷ lệ ứng tuyển cực cao dịp cuối năm.

### Động cơ 4 — Mở Nguồn Traffic Mới (Bắt buộc nếu đánh lên 100% KPI)
*Nếu chỉ dựa vào Job Listing/Job Detail cũ rất khó đẩy lên trần 10–13M PV/tháng. Kịch bản 100% bắt buộc 3 mũi nhọn mở rộng:*
1. **Mở rộng cấu trúc Ngành nghề + Sub-category trên Menu + Địa giới hành chính mới:** Đây là lượng URL programmatic mới lớn nhất đang bị treo từ GĐ1 — cần C-level/PO CRV chốt trong T12 để kịp index trước T2/2027.
2. **Bùng nổ Cụm Tool + Tạo CV / Mẫu CV + Blog mùa quyết toán & nhảy việc (T1–T3):** Đẩy golive sub-folder `Tạo CV / Mẫu CV` + 4 tool mới (Lương tháng 13, Thưởng Tết, OT, Trợ cấp thôi việc) + 40 bài Blog bổ trợ. Mục tiêu đẩy cụm này từ `47K PV` lên `250K–400K+ PV/tháng`.
3. **Nhân bản cụm Programmatic tăng trưởng (`Job × Company`, `Remote / AI / Part-time`):** Khai thác nhóm trang công ty (đang tăng trưởng dương +38,9%) và keyword gap `Job × Title` (~128K traffic tiềm năng).

---

## 4. Ma trận Lựa chọn Chiến lược & Điều kiện Kích hoạt (Decision Gate)

| Tiêu chí | Phương án 1: Đảm bảo Sàn 80% (An toàn Nghiệm thu) | Phương án 2: Đánh Đủ 100% (Toàn vẹn Phí KPI) |
|---|---|---|
| **Mục tiêu 5 tháng** | **28,4M – 33,8M PV** · **318K – 383K Apply** | **44,0M – 50,8M PV** · **523K – 604K Apply** |
| **Trọng tâm nguồn lực** | **80% lực** dồn vào Kỹ thuật P0/P1 + 180 URL JL cốt lõi + Textlink + CR/Apply | **100% lực** + Mở rộng mạnh Sub-cate ngành, Cụm Tạo CV/Tool, Job×Company & mở rộng Offpage |
| **Điều kiện phụ thuộc phía CRV** | Dev CRV fix xong **P0 (#1, #19, #5)** trong T12 + giữ nguồn Google Jobs | Toàn bộ điều kiện của 80% **CỘNG THÊM** CRV phải mở cấu trúc ngành, golive Tạo CV subfolder & 4 Tool mới trước 15/01 |
| **Ngưỡng chuyển chế độ (Gate 15/01/2027)** | Nếu **T12 đạt ≥ 3,8–4,4M PV** và **T1 giữ ≥ 4,3–5,1M PV**, khóa chắc cửa 80% và đẩy mạnh Apply lên 95–100%. | Chỉ theo đuổi 100% PV nếu **trước 15/01/2027**: (1) P0 Technical đã `Live Verified` 100%, (2) Sub-cate ngành & Tạo CV đã golive, (3) Run-rate T12 đạt ≥ **5,7M PV**. Nếu không đạt cả 3 → kích hoạt **Backup Plan dồn 100% bảo vệ mốc 80% PV + tối đa hóa Apply** và dùng `SLA Dependency Log` đàm phán gia hạn/nghiệm thu với CRV. |

---

## 5. Lộ trình Hành động 3 Pha cho Team (12/2026 – 04/2027)

### Pha 1: Cầm máu & Mở khóa nền (09/12/2026 – 10/01/2027)
- **Mục tiêu số:** PV `3,7–4,4M` (sàn 80%) hoặc `5,7M+` (đích 100%); Apply `58–78K`.
- **Việc bắt buộc:**
  1. Chốt 1 bộ số KPI duy nhất với CRV (`78,29M` vs `85,01M`) và **chính thức gửi Dependency Escalation** (4 lỗi P0 + Mở ngành + Tạo CV) kèm tác động KPI.
  2. Fix & `Live Verified` lỗi `#1 HTML <2MB`, `#19 Trang 0 tin`, `#5 & #9`.
  3. Hoàn thành `180 bài Audit/Content JL` + `1.119 cặp Dynamic Link` + `20 bài Blog Tool/Tết`.
  4. Ngay khi P0 verified → mở lại **Textlink Sidebar (2.400 link/tháng)** + Backlink báo PR.

### Pha 2: Chuẩn bị Bệ phóng Trước Tết (11/01/2027 – 10/02/2027)
- **Mục tiêu số:** PV `4,3–6,6M`; Apply `51–84K` (lưu ý nghỉ Tết từ ~04–10/02/2027).
- **Việc bắt buộc:**
  1. **Gate kiểm tra 15/01:** Đánh giá khả năng chạy 100% vs khóa sàn 80%.
  2. Phủ xong cụm **Tool Tết/Thuế/Lương + Subfolder Tạo CV/Mẫu CV** và bài **Thời vụ/Part-time** để hút traffic mùa cận Tết.
  3. Hoàn tất golive **11 Template Job Detail + Hub Tất cả việc làm + Gợi ý job trang Applythanks**.
  4. Chuẩn hóa index toàn bộ nhóm **URL Ngành nghề mới + Địa giới mới + Job × Company** trước tuần nghỉ Tết để Google crawl kịp trước ngày mở hàng.

### Pha 3: Tổng tấn công Sóng Sau Tết (11/02/2027 – 30/04/2027)
- **Mục tiêu số (gánh ~65–72% lượng bù 5 tháng):** T2 `5,7–10,1M PV` · T3 `7,7–13,7M PV` · T4 `7,1–12,7M PV`; Apply `60–157K/tháng`.
- **Việc bắt buộc:**
  1. Dồn toàn bộ **Onpage + Internal Link + Textlink đợt 2** vào 4 nhóm ngành có nhu cầu tuyển dụng & Apply cao nhất sau Tết (Kế toán, Sales/Bán hàng, Marketing, Ngân hàng/IT/Sản xuất).
  2. Tối ưu tốc độ & **Pageviews/Session ≥ 7,8–8,0** (tối đa hóa lượng job gợi ý liên quan trên JL, JD, Job Expired, trang Applythanks).
  3. Theo dõi sát hàng ngày trên Looker/GA4 (`CR` & `Google Jobs`) để điều chỉnh ngay nếu 1 cụm ngành bị tụt index hoặc rớt rich results.
  4. **Tháng 04/2027 (hoặc tận dụng điều khoản +60 ngày gia hạn nếu có blocker CRV quá hạn):** Tổng hợp hồ sơ nghiệm thu theo Sổ cái phạm vi + Bảng bằng chứng SLA phụ thuộc phía CRV.
