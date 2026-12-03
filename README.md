# 📊 Vietnam Price Watch — Interactive CPI Monitoring Dashboard

Ứng dụng web trực quan hóa và phân tích diễn biến Chỉ số giá tiêu dùng (CPI) Việt Nam giai đoạn **01/2020 – 10/2026** (82 tháng quan sát liên tục) dựa trên dữ liệu từ các **Thông cáo báo chí tình hình kinh tế - xã hội của Cục Thống kê Việt Nam (NSO)**.

🔗 **Live Dashboard:** [https://vietnam-price-watch-xyc8tjzvquappjwulc63e9a.streamlit.app](https://vietnam-price-watch-xyc8tjzvquappjwulc63e9a.streamlit.app)

---

## 🧭 Cấu trúc 3 trang chức năng trên Dashboard

1. **`CPI Overview` (`1_CPI_Overview.py`):**
   - Bộ lọc khoảng năm (2020–2026) trên Sidebar đồng bộ cho toàn bộ KPI và biểu đồ trên trang.
   - 4 thẻ KPI tại kỳ quan sát cuối của khoảng lọc: **CPI MoM (`+0,20%` tại T10/2026)**, **CPI YoY (`+5,09%` tại T10/2026)**, **So với Tháng 12/2025 (`+4,41%`, kèm chỉ số `CPI_YTD`)**, và **Kỳ cuối khoảng lọc / Toàn bộ dữ liệu**.
   - Biểu đồ chính chuyển đổi linh hoạt giữa 2 chỉ tiêu tốc độ biến động (`YoY %` và `MoM %`) và biểu đồ phụ so sánh quỹ đạo `CPI YoY (%)` từ Tháng 1 đến Tháng 12 qua các năm trong khoảng lọc.
2. **`Category Comparison` (`pages/2_Category_Comparison.py`):**
   - Đối chiếu đa chiều 11 nhóm hàng hóa và dịch vụ tiêu dùng chính (`G01` – `G11`) với bộ lọc chọn nhóm hàng, chỉ tiêu (`YoY %` / `MoM %`) và khoảng giai đoạn.
   - Tích hợp 3 góc nhìn khám phá dữ liệu: **Biểu đồ đường xu hướng nhiều nhóm**, **Biểu đồ thanh xếp hạng theo kỳ/giai đoạn**, **Bản đồ nhiệt (Heatmap) biến động theo tháng**, kèm **Bảng dữ liệu chi tiết** trực tiếp bên dưới.
3. **`Inflation Insights` (`pages/3_Inflation_Insights.py`):**
   - 4 thẻ KPI điểm nhấn biến động mạnh nhất/thấp nhất của 11 nhóm hàng tại kỳ mới nhất (`10/2026`).
   - 2 biểu đồ cột ngang đối chiếu **Biên độ dao động giá tháng (`Std MoM %`)** và **Tốc độ tăng cùng kỳ tại `10/2026` (`YoY %`)**, kèm ghi chú cảnh báo QA.
   - Hệ thống **7 phát hiện phân tích chuyên sâu (`INS_01` – `INS_07`)** với số liệu chứng minh, diễn giải kinh tế và trích dẫn thông cáo NSO tương ứng.
4. **Khối `Data & Methodology` (tích hợp trên cả 3 trang & Sidebar):**
   - Công khai phương pháp tính, nguyên tắc QA, **Từ điển biến 13 trường dữ liệu chuẩn hóa (5 cột)** và cho phép tải trực tiếp 2 tập dữ liệu CSV chuẩn hóa (`cpi_overall.csv` và `cpi_categories.csv`).

---

## 🗂️ Cấu trúc thư mục dự án

```text
vietnam-price-watch/
├── 1_CPI_Overview.py               # Trang 1: Tổng quan CPI chung
├── pages/
│   ├── 2_Category_Comparison.py    # Trang 2: Xu hướng, Xếp hạng, Heatmap & Bảng dữ liệu 11 nhóm
│   └── 3_Inflation_Insights.py     # Trang 3: Biểu đồ đối chiếu & 7 phát hiện lạm phát
├── utils/
│   ├── data_loader.py              # Đọc dữ liệu chuẩn hóa từ data/processed/
│   └── methodology.py              # Render khối nguồn dữ liệu, Data Dictionary & tải CSV
├── data/
│   ├── raw/                        # DATASET.xlsx, data_dictionary.xlsx
│   └── processed/                  # cpi_overall.csv, cpi_categories.csv, cpi_summary.csv
├── outputs/                        # Bảng thống kê Excel, kiểm định QA & biểu đồ phân tích
├── requirements.txt
└── README.md