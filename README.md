# 📊 Vietnam Price Watch — Interactive CPI Monitoring Dashboard

Ứng dụng web trực quan hóa và phân tích diễn biến Chỉ số giá tiêu dùng (CPI) Việt Nam giai đoạn **01/2020 – 10/2026** (82 tháng quan sát liên tục) theo chuỗi dữ liệu chính thức của **Cục Thống kê Việt Nam (NSO)**.

🔗 **Live Dashboard:** [https://vietnam-price-watch-xyc8tjzvquappjwulc63e9a.streamlit.app](https://vietnam-price-watch-xyc8tjzvquappjwulc63e9a.streamlit.app)

---

## 🧭 Cấu trúc 3 trang chức năng trên Dashboard

1. **`CPI Overview` (`1_CPI_Overview.py`):**
   - Theo dõi bức tranh tổng thể lạm phát Việt Nam qua bộ lọc khoảng năm (2020–2026).
   - Hiển thị 4 thẻ KPI chính tại kỳ mới nhất (Tháng 10/2026): **Lạm phát YoY (`+5,09%`)**, **Biến động MoM (`+0,20%`)**, **Lạm phát YoY bình quân giai đoạn (`3,26%`)**, và **Mức tăng so với T12/2025 (`+4,41%`, kèm chỉ số gốc `Base_2024 = 108,88`)**.
   - Biểu đồ chuỗi thời gian tương tác chuyển đổi linh hoạt giữa 5 chỉ tiêu (`YoY_Pct`, `MoM_Pct`, `CPI_YoY`, `CPI_MoM`, `CPI_YTD` / `Base_2024`) và vùng tô màu giai đoạn.
2. **`Category Comparison` (`pages/2_Category_Comparison.py`):**
   - So sánh đa chiều 11 nhóm hàng hóa và dịch vụ tiêu dùng chính (`G01` – `G11`).
   - Biểu đồ đường đa chuỗi so sánh xu hướng tăng giá theo thời gian và biểu đồ thanh ngang xếp hạng mức độ biến động (`Std MoM`) hoặc tốc độ tăng giá tại từng kỳ.
3. **`Inflation Insights` (`pages/3_Inflation_Insights.py`):**
   - 4 thẻ KPI điểm nhấn biến động mạnh nhất/thấp nhất tại kỳ báo cáo mới nhất (`10/2026`).
   - Hệ thống **7 phát hiện phân tích chuyên sâu (`INS_01` – `INS_07`)** kèm số liệu chứng minh, diễn giải kinh tế và trích dẫn nguồn cụ thể từ NSO.
4. **Khối `Data & Methodology` (tích hợp trên cả 3 trang & Sidebar):**
   - Trình bày nguồn dữ liệu, công thức tính chỉ tiêu, nguyên tắc kiểm soát chất lượng QA, **Từ điển biến 13 trường dữ liệu chuẩn hóa (5 cột)** và cho phép tải trực tiếp các file CSV (`cpi_overall.csv`, `cpi_categories.csv`, `cpi_summary.csv`).

---

## 🗂️ Cấu trúc thư mục dự án

```text
vietnam-price-watch/
├── 1_CPI_Overview.py               # Trang 1: Tổng quan CPI chung
├── pages/
│   ├── 2_Category_Comparison.py    # Trang 2: So sánh 11 nhóm hàng
│   └── 3_Inflation_Insights.py     # Trang 3: 7 phát hiện phân tích lạm phát
├── utils/
│   ├── data_loader.py              # Đọc và chuẩn hóa dữ liệu từ data/processed/
│   └── methodology.py              # Render khối nguồn dữ liệu, Data Dictionary & tải CSV
├── data/
│   ├── raw/                        # DATASET.xlsx, data_dictionary.xlsx
│   └── processed/                  # cpi_overall.csv, cpi_categories.csv, cpi_summary.csv
├── outputs/                        # Bảng thống kê Excel, kiểm định QA & biểu đồ phân tích
├── requirements.txt
└── README.md