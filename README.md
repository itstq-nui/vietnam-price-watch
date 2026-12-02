# 📊 Vietnam Price Watch — Interactive CPI Monitoring Dashboard

Ứng dụng web trực quan hóa và phân tích diễn biến Chỉ số giá tiêu dùng (CPI) Việt Nam giai đoạn **01/2020 – 10/2026** (82 tháng quan sát liên tục) theo số liệu từ các **Thông cáo báo chí tình hình kinh tế - xã hội của Cục Thống kê Việt Nam (NSO)**.

🔗 **Live Dashboard:** [https://vietnam-price-watch-xyc8tjzvquappjwulc63e9a.streamlit.app](https://vietnam-price-watch-xyc8tjzvquappjwulc63e9a.streamlit.app)

---

## 🧭 Cấu trúc 3 trang chức năng trên Dashboard

1. **`CPI Overview` (`1_CPI_Overview.py`):**
   - Theo dõi bức tranh tổng thể lạm phát Việt Nam qua bộ lọc khoảng năm (2020–2026).
   - 4 thẻ KPI tại kỳ mới nhất (Tháng 10/2026): **Lạm phát YoY (`+5,09%`)**, **Biến động MoM (`+0,20%`)**, **Lạm phát YoY bình quân giai đoạn (`3,26%`)**, và **So với T12/2025 (`+4,41%`, kèm chỉ số gốc `Base_2024 = 108,88`)**.
   - Biểu đồ chuỗi thời gian tương tác chuyển đổi giữa 5 chỉ tiêu tách bạch tốc độ biến động (%) và mức chỉ số (Index).
2. **`Category Comparison` (`pages/2_Category_Comparison.py`):**
   - Đối chiếu đa chiều 11 nhóm hàng hóa và dịch vụ tiêu dùng chính (`G01` – `G11`).
   - Biểu đồ đường đa chuỗi so sánh xu hướng tăng giá theo thời gian và biểu đồ thanh ngang xếp hạng độ lệch chuẩn biến động giá tháng (`Std MoM`) hoặc tốc độ tăng giá tại từng kỳ.
3. **`Inflation Insights` (`pages/3_Inflation_Insights.py`):**
   - 4 thẻ KPI điểm nhấn biến động mạnh nhất/thấp nhất tại kỳ báo cáo `10/2026`.
   - 2 biểu đồ cột ngang đối chiếu trực quan **Biên độ dao động giá tháng (`Std MoM %`)** và **Tốc độ tăng cùng kỳ tại `10/2026` (`YoY %`)** của 11 nhóm hàng.
   - Hệ thống **7 phát hiện phân tích chuyên sâu (`INS_01` – `INS_07`)** kèm số liệu chứng minh, diễn giải kinh tế và trích dẫn thông cáo NSO tương ứng.
4. **Khối `Data & Methodology` (tích hợp trên cả 3 trang & Sidebar):**
   - Công khai phương pháp tính, nguyên tắc QA, **Từ điển biến 13 trường dữ liệu chuẩn hóa (5 cột)** và cho phép tải trực tiếp 3 tập dữ liệu CSV (`cpi_overall.csv`, `cpi_categories.csv`, `cpi_summary.csv`).

---

## 🗂️ Cấu trúc thư mục dự án

```text
vietnam-price-watch/
├── 1_CPI_Overview.py               # Trang 1: Tổng quan CPI chung
├── pages/
│   ├── 2_Category_Comparison.py    # Trang 2: So sánh 11 nhóm hàng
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