import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_categories_data, load_summary_data
from utils.methodology import render_sidebar_methodology, render_footer_methodology, DATA_LAST_UPDATED

# 1. Cấu hình trang
st.set_page_config(
    page_title="Vietnam Price Watch | Inflation Insights",
    page_icon="💡",
    layout="wide"
)

# 2. Tải dữ liệu
df_cats = load_categories_data()
df_summary = load_summary_data()
render_sidebar_methodology()

df_sum_11 = df_summary[df_summary["Group_Code"] != "CPI_ALL"].copy()
df_sum_11["Label"] = df_sum_11["Group_Code"] + " - " + df_sum_11["Category_Name"]

st.title("💡 Inflation Insights — Phát hiện & Phân tích chuyên sâu")
st.markdown("Kết hợp **phát hiện định lượng tự động từ dữ liệu** và **diễn giải bối cảnh kinh tế có dẫn nguồn**.")
st.divider()

# ==============================================================================
# PHẦN 1: AUTOMATED INSIGHTS (TỰ ĐỘNG TỪ QUY TẮC & SỐ LIỆU)
# ==============================================================================
st.header("1. Automated Insights (Phát hiện định lượng tự động)")
st.caption("Các chỉ số dưới đây được hệ thống trích xuất tự động dựa trên quy tắc thống kê từ bộ dữ liệu chuẩn hóa (01/2020 – 10/2026).")

latest_date = df_cats["Date"].max()
latest_period = latest_date.strftime("%m/%Y")
df_latest = df_cats[df_cats["Date"] == latest_date].copy()

# Quy tắc 1: YoY cao nhất kỳ mới nhất (10/2026)
top_yoy_latest = df_latest.loc[df_latest["YoY_Pct"].idxmax()]
# Quy tắc 2: Biến động MoM lớn nhất toàn kỳ (Std MoM)
top_vol = df_sum_11.loc[df_sum_11["Std_MoM_Pct"].idxmax()]
# Quy tắc 3: TB YoY cao nhất toàn kỳ (2020-2026)
top_mean_yoy = df_sum_11.loc[df_sum_11["Mean_YoY_2020_2026_Pct"].idxmax()]
# Quy tắc 4: Nhóm duy nhất giảm giá bình quân (TB YoY âm)
min_mean_yoy = df_sum_11.loc[df_sum_11["Mean_YoY_2020_2026_Pct"].idxmin()]

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric(
        label=f"YoY cao nhất kỳ {latest_period}",
        value=f"{top_yoy_latest['YoY_Pct']:+.2f}%",
        delta=f"{top_yoy_latest['Group_Code']} - {top_yoy_latest['Category_Name']}",
        delta_color="off"
    )
with k2:
    st.metric(
        label="Biến động MoM lớn nhất (2020–2026)",
        value=f"Std = {top_vol['Std_MoM_Pct']:.2f}%",
        delta=f"{top_vol['Group_Code']} - {top_vol['Category_Name']}",
        delta_color="off"
    )
with k3:
    st.metric(
        label="TB YoY cao nhất toàn kỳ (2020–2026)",
        value=f"{top_mean_yoy['Mean_YoY_2020_2026_Pct']:+.2f}%",
        delta=f"{top_mean_yoy['Group_Code']} - {top_mean_yoy['Category_Name']}",
        delta_color="off"
    )
with k4:
    st.metric(
        label="TB YoY thấp nhất toàn kỳ (2020–2026)",
        value=f"{min_mean_yoy['Mean_YoY_2020_2026_Pct']:+.2f}%",
        delta=f"{min_mean_yoy['Group_Code']} - {min_mean_yoy['Category_Name']}",
        delta_color="off"
    )

st.subheader("Bảng xếp hạng 11 nhóm hàng theo các tiêu chí thống kê")
st.caption("ℹ️ **Quy ước xếp hạng:** Hạng 1 tương ứng với giá trị cao nhất của chỉ tiêu trong 11 nhóm (xếp hạng giảm dần, xử lý đồng hạng theo `method='min'`).")

rank_df = df_sum_11[[
    "Group_Code", "Category_Name", "Mean_MoM_Pct", "Std_MoM_Pct",
    "Mean_YoY_2020_2026_Pct", "YoY_T10_2026_Pct", "YTD_10M_2026_Pct"
]].copy()

rank_df["Hạng TB MoM"] = rank_df["Mean_MoM_Pct"].rank(ascending=False, method="min").astype(int)
rank_df["Hạng Biến động (Std)"] = rank_df["Std_MoM_Pct"].rank(ascending=False, method="min").astype(int)
rank_df["Hạng TB YoY"] = rank_df["Mean_YoY_2020_2026_Pct"].rank(ascending=False, method="min").astype(int)
rank_df["Hạng YoY T10/2026"] = rank_df["YoY_T10_2026_Pct"].rank(ascending=False, method="min").astype(int)

rank_display = rank_df.rename(columns={
    "Group_Code": "Mã nhóm",
    "Category_Name": "Tên nhóm hàng tiêu dùng",
    "Mean_MoM_Pct": "TB MoM (%)",
    "Std_MoM_Pct": "Độ lệch chuẩn MoM (%)",
    "Mean_YoY_2020_2026_Pct": "TB YoY 20–26 (%)",
    "YoY_T10_2026_Pct": "YoY T10/2026 (%)",
    "YTD_10M_2026_Pct": "YTD 10T/2026 (%)"
}).sort_values("Hạng YoY T10/2026")

st.dataframe(
    rank_display.style.format({
        "TB MoM (%)": "{:+.2f}",
        "Độ lệch chuẩn MoM (%)": "{:.2f}",
        "TB YoY 20–26 (%)": "{:+.2f}",
        "YoY T10/2026 (%)": "{:+.2f}",
        "YTD 10T/2026 (%)": "{:+.2f}"
    }),
    width="stretch",
    hide_index=True
)

st.divider()

# ==============================================================================
# PHẦN 2: CONTEXTUAL INSIGHTS (PHÂN TÍCH KINH TẾ CÓ DẪN NGUỒN)
# ==============================================================================
st.header("2. Contextual Insights (Phát hiện chuyên sâu có diễn giải kinh tế)")
st.markdown("Mỗi nhận định được cấu trúc chuẩn hóa gồm: **Chỉ tiêu – Số liệu chứng minh – Biểu đồ/Bảng hỗ trợ – Diễn giải – Nguồn tham khảo & Giới hạn**.")

def render_insight_card(title, group_period, indicator, evidence, interpretation, source_limit, chart_fig=None, expanded=True):
    with st.expander(title, expanded=expanded):
        col_text, col_vis = st.columns([1.2, 1]) if chart_fig is not None else (st.container(), None)
        with col_text:
            st.markdown(f"""
            * **Nhóm hàng & Kỳ quan sát:** {group_period}
            * **Chỉ tiêu sử dụng:** {indicator}
            * **Số liệu chứng minh:** {evidence}
            * **Diễn giải kinh tế:** {interpretation}
            * **Nguồn tham khảo & Giới hạn:** {source_limit}
            """)
        if chart_fig is not None and col_vis is not None:
            with col_vis:
                st.plotly_chart(chart_fig, width="stretch")

# Biểu đồ hỗ trợ Insight 1 (Diễn biến G07 Giao thông)
df_g07 = df_cats[df_cats["Group_Code"] == "G07"]
fig_g07 = px.line(
    df_g07, x="Date", y="YoY_Pct",
    labels={"Date": "Thời gian", "YoY_Pct": "YoY (%)"},
    title="Biến động YoY (%) nhóm G07 - Giao thông (2020–2026)"
)
fig_g07.add_hline(y=0, line_dash="dash", line_color="gray")
fig_g07.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10))

render_insight_card(
    title="📌 Insight 1: Nhóm Giao thông (G07) có biên độ dao động lớn nhất toàn rổ và dẫn đầu mức tăng YoY tại Tháng 10/2026",
    group_period="G07 – Giao thông | Toàn giai đoạn 01/2020 – 10/2026 và kỳ 10/2026",
    indicator="Độ lệch chuẩn MoM (Std MoM %) và Tốc độ tăng cùng kỳ (YoY %)",
    evidence="Std MoM đạt 3,04% (Hạng 1/11 nhóm), đỉnh tăng tháng +12,85% và đáy giảm -13,86% (04/2020). Tại Tháng 10/2026, YoY đạt +15,57% và YTD đạt +15,60%.",
    interpretation="Độ lệch chuẩn lớn phản ánh đặc tính dao động mạnh theo hai chiều (tăng sốc và giảm sâu) gắn với chu kỳ điều chỉnh giá nhiên liệu, không đồng nghĩa nhóm này luôn tăng giá liên tục trong mọi năm. Tại kỳ 10/2026, đà tăng YoY cao tạo áp lực trực tiếp lên mặt bằng giá chung.",
    source_limit="Số liệu: Cục Thống kê Việt Nam (NSO). Giới hạn: Chưa tính mức đóng góp điểm phần trăm của G07 cho năm 2026 do chưa cập nhật quyền số kỳ gốc 2024.",
    chart_fig=fig_g07,
    expanded=True
)

# Biểu đồ hỗ trợ Insight 2 (So sánh G04 và G01)
df_g01_g04 = df_cats[df_cats["Group_Code"].isin(["G01", "G04"])]
fig_g01_g04 = px.line(
    df_g01_g04, x="Date", y="YoY_Pct", color="Category_Name",
    labels={"Date": "Thời gian", "YoY_Pct": "YoY (%)", "Category_Name": "Nhóm"},
    title="Xu hướng YoY (%) của G01 và G04 (2020–2026)"
)
fig_g01_g04.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10), legend=dict(orientation="h", y=-0.3))

render_insight_card(
    title="📌 Insight 2: Nhóm Nhà ở, điện nước, chất đốt & VLXD (G04) và Hàng ăn (G01) duy trì mặt bằng tăng bình quân cao nhất",
    group_period="G04 và G01 | Giai đoạn 01/2020 – 10/2026 (n = 82 tháng)",
    indicator="Trung bình cộng YoY (TB YoY %) và Quyền số 2020–2025 (%)",
    evidence="G04 có TB YoY đạt +4,41%/năm (Hạng 1/11), YoY T10/2026 đạt +6,50%. G01 có TB YoY đạt +4,08%/năm (Hạng 2/11) và chiếm quyền số lớn nhất rổ CPI giai đoạn 2020–2025 (33,56%).",
    interpretation="Khác với biến động giật cục của Giao thông, G04 và G01 có độ lệch chuẩn MoM thấp hơn nhiều (0,82% và 0,63%) nhưng duy trì tốc độ tăng dương ổn định qua nhiều năm, tạo nên nền lạm phát cơ bản của tiêu dùng hộ gia đình.",
    source_limit="Số liệu: NSO (01/2020 – 10/2026). Cần Trà bổ sung trích dẫn cụ thể các đợt điều chỉnh giá điện/nước và biến động giá lương thực thực phẩm theo thông cáo NSO.",
    chart_fig=fig_g01_g04,
    expanded=True
)

render_insight_card(
    title="📌 Insight 3: Tính mùa vụ điều tiết ở Giáo dục (G09) & Y tế (G06) và vai trò giảm xóc của Thông tin – Truyền thông (G08)",
    group_period="G09, G06 và G08 | Giai đoạn 01/2020 – 10/2026",
    indicator="Độ lệch chuẩn MoM (%), Max MoM (%) và TB YoY (%)",
    evidence="G09 đứng Hạng 2 về biến động (Std = 1,36%, Max MoM +8,06%); G06 đứng Hạng 3 về biến động (Std = 1,13%, Max MoM +9,47% vào 01/2025). Ngược lại, G08 là nhóm duy nhất có TB YoY âm (-0,56%) và Std MoM thấp nhất (0,10%).",
    interpretation="Biến động của G09 và G06 tập trung thành các bước nhảy cục bộ theo lộ trình học phí đầu năm học mới và khung giá dịch vụ y tế. Trong khi đó, G08 duy trì xu hướng giảm giá nhẹ nhờ cạnh tranh dịch vụ viễn thông và thiết bị công nghệ.",
    source_limit="Số liệu: NSO. Lưu ý: Các điểm tăng đột biến (Max MoM > 5%) đã được giữ nguyên theo dữ liệu gốc và đang đối chiếu với thông cáo báo chí NSO từng kỳ.",
    chart_fig=None,
    expanded=True
)

st.caption(f"📌 **Nguồn dữ liệu:** Cục Thống kê Việt Nam (NSO) | **Cập nhật:** {DATA_LAST_UPDATED}.")
render_footer_methodology()