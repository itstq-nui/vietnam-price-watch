import streamlit as st
import pandas as pd
from utils.data_loader import load_overall_data, load_categories_data

# Ngày cập nhật dữ liệu thực tế (cố định theo kỳ chốt dataset, không dùng ngày hệ thống)
DATA_LAST_UPDATED = "Tháng 10/2026 (Dữ liệu chính thức đến hết kỳ 10/2026)"

def render_sidebar_methodology():
    """Hiển thị tóm tắt nguồn và kỳ dữ liệu ở thanh bên (Sidebar)."""
    st.sidebar.divider()
    st.sidebar.markdown("### 📚 Data & Methodology")
    st.sidebar.caption(
        f"**Nguồn:** Cục Thống kê Việt Nam (NSO)\n\n"
        f"**Phạm vi:** 01/2020 – 10/2026 (82 kỳ)\n\n"
        f"**Cập nhật:** {DATA_LAST_UPDATED}"
    )

def render_footer_methodology():
    """Hiển thị khu vực Data & Methodology đầy đủ ở cuối mỗi trang."""
    st.divider()
    with st.expander("📖 Data & Methodology — Nguồn dữ liệu, Định nghĩa chỉ tiêu & Tải dữ liệu", expanded=False):
        tab1, tab2, tab3 = st.tabs(["1. Nguồn & Phương pháp", "2. Từ điển biến (Data Dictionary)", "3. Tải dữ liệu chuẩn hóa"])
        
        with tab1:
            st.markdown(f"""
            * **Nguồn dữ liệu:** Tổng hợp từ các báo cáo và thông cáo tình hình kinh tế – xã hội hàng tháng của **Cục Thống kê Việt Nam (NSO)**.
            * **Phạm vi thời gian:** Từ **Tháng 01/2020 đến Tháng 10/2026** (82 tháng quan sát liên tục). Riêng dữ liệu năm 2026 hiện có đến hết **Tháng 10/2026**.
            * **Thời điểm cập nhật dữ liệu:** {DATA_LAST_UPDATED}.
            * **Định nghĩa các chỉ tiêu chính:**
              * `MoM (%)` *(Month-on-Month)*: Tốc độ tăng/giảm giá của tháng báo cáo so với tháng liền trước (`CPI_MoM - 100`).
              * `YoY (%)` *(Year-on-Year)*: Tốc độ tăng/giảm giá của tháng báo cáo so với cùng kỳ năm trước (`CPI_YoY - 100`).
              * `CPI_YTD`: Chỉ số giá của tháng báo cáo so với **Tháng 12 năm trước** (chỉ có dữ liệu công bố từ năm 2026). Không thay thế bằng bình quân nhiều tháng.
              * `Base_2024`: Chỉ số giá so với kỳ gốc **Năm 2024 = 100** (áp dụng từ năm 2026).
            * **Nguyên tắc xử lý & Giới hạn dữ liệu:**
              * **Không nối chuỗi mức chỉ số trước năm 2026:** Dữ liệu mức chỉ số kỳ gốc 2024 (`Base_2024`) và so với tháng 12 năm trước (`CPI_YTD`) chỉ được NSO công bố từ tháng 01/2026; do chưa có hệ số chuyển đổi gốc chính thức, nghiên cứu giữ nguyên giá trị trống (`NaN`) cho giai đoạn 2020–2025 và **không thực hiện nối chuỗi** về trước năm 2026.
              * **Không tự tính Core CPI (Lạm phát cơ bản)** bằng cách loại thủ công một số nhóm hàng khỏi rổ 11 nhóm; chỉ hiển thị khi có chuỗi số liệu Core CPI chính thức từ NSO.
              * **Ghi nhận kỹ thuật về 7 quan sát chênh lệch năm 2026:** Trong năm 2026, dữ liệu ghi nhận 7 quan sát có chênh lệch giữa tốc độ tăng `CPI_YoY` do NSO công bố và mức biến động tính lũy kế từ chuỗi `CPI_MoM` (tập trung ở nhóm **G07 – Giao thông** các tháng `T01–T05/2026` và **G09 – Giáo dục** các tháng `T09–T10/2026`). Các quan sát này được giữ nguyên theo số liệu công bố và đánh dấu để kiểm tra, đối chiếu thêm với phương pháp tính và tài liệu thống kê gốc; nghiên cứu không tự điều chỉnh hoặc thay thế số liệu khi chưa xác định được nguyên nhân chênh lệch.
              * **Không tính mức đóng góp năm 2026:** Nhóm không thực hiện tính toán mức đóng góp của 11 nhóm hàng vào CPI chung năm 2026 do chưa xác minh được bộ quyền số phù hợp với kỳ gốc 2024 từ tài liệu thống kê chính thức. Quyền số giai đoạn 2020–2025 không được sử dụng thay thế cho mục đích này.
            """)

        with tab2:
            st.markdown("#### Danh mục các trường dữ liệu chuẩn hóa (`cpi_overall.csv` & `cpi_categories.csv`)")
            dict_data = [
                (
                    "Date",
                    "Date (YYYY-MM-DD)",
                    "Ngày đầu tháng của kỳ quan sát (01/2020 – 10/2026)",
                    "Chuẩn hóa từ Year & Month",
                    "DATASET.xlsx (Sheet TỔNG HỢP)",
                ),
                (
                    "Year",
                    "Integer",
                    "Năm quan sát (2020 – 2026)",
                    "Năm dương lịch",
                    "DATASET.xlsx",
                ),
                (
                    "Month",
                    "Integer",
                    "Tháng quan sát (1 – 12)",
                    "Tháng dương lịch",
                    "DATASET.xlsx",
                ),
                (
                    "Group_Code",
                    "String",
                    "Mã định danh đối tượng: CPI_ALL (CPI chung) và G01–G11 (11 nhóm hàng)",
                    "Mã phân loại",
                    "DATASET.xlsx",
                ),
                (
                    "Category_Type",
                    "String",
                    "Phân loại cấp độ: 'CPI chung' hoặc '11 Nhóm hàng chính'",
                    "Phân loại",
                    "DATASET.xlsx",
                ),
                (
                    "Category_Name",
                    "String",
                    "Tên đầy đủ của chỉ số CPI chung hoặc nhóm hàng hóa, dịch vụ tiêu dùng",
                    "Văn bản",
                    "DATASET.xlsx / NSO",
                ),
                (
                    "Weight_2020_2025",
                    "Float",
                    "Quyền số tính CPI giai đoạn 2020–2025 (năm 2026 để trống do chưa xác minh được bộ quyền số phù hợp với kỳ gốc 2024)",
                    "Phần trăm (%)",
                    "Cục Thống kê (NSO)",
                ),
                (
                    "CPI_MoM",
                    "Float",
                    "Chỉ số giá tiêu dùng kỳ báo cáo so với tháng trước (Tháng trước = 100)",
                    "Điểm chỉ số (Gốc tháng trước = 100)",
                    "DATASET.xlsx / NSO",
                ),
                (
                    "MoM_Pct",
                    "Float",
                    "Tốc độ tăng/giảm giá so với tháng trước: MoM_Pct = CPI_MoM - 100",
                    "Phần trăm (%)",
                    "Tính từ CPI_MoM",
                ),
                (
                    "CPI_YoY",
                    "Float",
                    "Chỉ số giá tiêu dùng kỳ báo cáo so với cùng kỳ năm trước (Cùng kỳ năm trước = 100)",
                    "Điểm chỉ số (Cùng kỳ năm trước = 100)",
                    "DATASET.xlsx / NSO",
                ),
                (
                    "YoY_Pct",
                    "Float",
                    "Tốc độ tăng/giảm giá so với cùng kỳ năm trước: YoY_Pct = CPI_YoY - 100",
                    "Phần trăm (%)",
                    "Tính từ CPI_YoY",
                ),
                (
                    "CPI_YTD",
                    "Float",
                    "Chỉ số giá tiêu dùng kỳ báo cáo so với tháng 12 năm trước (Chỉ có từ 01/2026 – 10/2026; 2020–2025 là NaN)",
                    "Điểm chỉ số (Tháng 12 năm trước = 100)",
                    "DATASET.xlsx / NSO",
                ),
                (
                    "Base_2024",
                    "Float",
                    "Chỉ số giá tiêu dùng kỳ báo cáo so với kỳ gốc năm 2024 (Chỉ có từ 01/2026 – 10/2026; 2020–2025 là NaN)",
                    "Điểm chỉ số (Năm 2024 = 100)",
                    "DATASET.xlsx / NSO",
                ),
            ]

            dict_df = pd.DataFrame(
                dict_data,
                columns=[
                    "Tên biến",
                    "Kiểu dữ liệu",
                    "Ý nghĩa chi tiết",
                    "Đơn vị tính",
                    "Nguồn / Ghi chú",
                ],
            )
            st.dataframe(dict_df, width="stretch", hide_index=True)

        with tab3:
            c1, c2 = st.columns(2)
            df_ov = load_overall_data()
            df_ct = load_categories_data()
            with c1:
                st.download_button(
                    label="📥 Tải dữ liệu CPI chung (cpi_overall.csv)",
                    data=df_ov.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
                    file_name="cpi_overall_2020_2026.csv",
                    mime="text/csv"
                )
            with c2:
                st.download_button(
                    label="📥 Tải dữ liệu 11 nhóm hàng (cpi_categories.csv)",
                    data=df_ct.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
                    file_name="cpi_categories_2020_2026.csv",
                    mime="text/csv"
                )