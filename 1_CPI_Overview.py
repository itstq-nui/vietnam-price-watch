import streamlit as st
import plotly.express as px
from utils.data_loader import load_overall_data
from utils.methodology import render_sidebar_methodology, render_footer_methodology, DATA_LAST_UPDATED

# 1. Cấu hình trang
st.set_page_config(
    page_title="Vietnam Price Watch | CPI Overview",
    page_icon="📊",
    layout="wide"
)

# 2. Tải dữ liệu
df = load_overall_data()

st.title("📊 Vietnam Price Watch — Tổng quan CPI Việt Nam")
st.markdown("Theo dõi diễn biến Chỉ số Giá tiêu dùng (CPI chung) của Việt Nam giai đoạn **01/2020 – 10/2026**.")
st.divider()

# 3. Bộ lọc Sidebar
st.sidebar.header("Bộ lọc thời gian")
min_year = int(df["Year"].min())
max_year = int(df["Year"].max())

year_range = st.sidebar.slider(
    "Chọn khoảng năm hiển thị:",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

render_sidebar_methodology()

df_filtered = df[
    (df["Year"] >= year_range[0]) &
    (df["Year"] <= year_range[1])
].copy()

if df_filtered.empty:
    st.warning("Không có dữ liệu trong khoảng thời gian đã chọn.")
    st.stop()

# 4. Hàng 4 KPI Cards
latest_row = df_filtered.iloc[-1]
latest_period = latest_row["Date"].strftime("%m/%Y")
full_latest_period = df.iloc[-1]["Date"].strftime("%m/%Y")
first_period = df_filtered.iloc[0]["Date"].strftime("%m/%Y")

st.subheader(f"Chỉ số CPI chung tại kỳ quan sát cuối khoảng lọc ({latest_period})")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label=f"CPI MoM ({latest_period} vs. tháng trước)",
        value=f"{latest_row['MoM_Pct']:+.2f}%",
        delta=f"Chỉ số CPI_MoM: {latest_row['CPI_MoM']:.2f}",
        delta_color="off"
    )

with col2:
    st.metric(
        label=f"CPI YoY ({latest_period} vs. cùng kỳ)",
        value=f"{latest_row['YoY_Pct']:+.2f}%",
        delta=f"Chỉ số CPI_YoY: {latest_row['CPI_YoY']:.2f}",
        delta_color="off"
    )

with col3:
    if latest_row["Year"] == 2026 and not df_filtered["CPI_YTD"].isna().all():
        ytd_change = latest_row["CPI_YTD"] - 100
        st.metric(
            label="So với Tháng 12/2025 (CPI_YTD)",
            value=f"{ytd_change:+.2f}%",
            delta=f"Chỉ số CPI_YTD: {latest_row['CPI_YTD']:.2f}",
            delta_color="off"
        )
    else:
        st.metric(
            label="So với Tháng 12 năm trước (CPI_YTD)",
            value="Chưa có dữ liệu",
            delta="NSO chỉ công bố chỉ tiêu này từ 2026",
            delta_color="off"
        )

with col4:
    st.metric(
        label="Kỳ cuối khoảng lọc / Toàn bộ dữ liệu",
        value=f"{latest_period} (Dữ liệu đến {full_latest_period})",
        delta=f"Đang hiển thị {len(df_filtered)}/{len(df)} kỳ ({first_period} – {latest_period})",
        delta_color="off"
    )

st.divider()

# 5. Biểu đồ chính: Xu hướng CPI chung MoM và YoY
st.subheader("1. Biểu đồ chính: Xu hướng CPI chung theo thời gian")

metric_choice = st.radio(
    "Chọn chỉ tiêu hiển thị (tách biệt thang đo):",
    options=[
        "Tốc độ tăng cùng kỳ năm trước - YoY (%)",
        "Tốc độ tăng so với tháng trước - MoM (%)"
    ],
    horizontal=True
)

col_name = "YoY_Pct" if "YoY" in metric_choice else "MoM_Pct"
y_label = "YoY (%)" if col_name == "YoY_Pct" else "MoM (%)"

fig_trend = px.line(
    df_filtered,
    x="Date",
    y=col_name,
    markers=True,
    labels={"Date": "Thời gian", col_name: y_label},
    title=f"Diễn biến {metric_choice} giai đoạn {first_period} – {latest_period}"
)
fig_trend.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.6)
fig_trend.update_layout(hovermode="x unified", height=420)
st.plotly_chart(fig_trend, width="stretch")

st.divider()

# 6. Biểu đồ phụ: So sánh diễn biến CPI YoY giữa các năm trong khoảng lọc
st.subheader("2. Biểu đồ phụ: So sánh diễn biến CPI YoY (%) theo tháng qua các năm")

df_year_comp = df_filtered.copy()
df_year_comp["Tháng"] = df_year_comp["Month"].apply(lambda m: f"T{m:02d}")
df_year_comp["Năm"] = df_year_comp["Year"].astype(str)

fig_yearly = px.line(
    df_year_comp,
    x="Tháng",
    y="YoY_Pct",
    color="Năm",
    markers=True,
    labels={"Tháng": "Tháng trong năm", "YoY_Pct": "Tốc độ tăng cùng kỳ - YoY (%)", "Năm": "Năm"},
    title=f"So sánh quỹ đạo CPI YoY (%) từ Tháng 1 đến Tháng 12 ({year_range[0]} – {year_range[1]})"
)
fig_yearly.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.6)
fig_yearly.update_layout(hovermode="x unified", height=420)
st.plotly_chart(fig_yearly, width="stretch")

st.caption(
    f"📌 **Ghi chú:** Dữ liệu năm **2026** hiện mới cập nhật đến hết **Tháng 10/2026** (chưa có dữ liệu Tháng 11 và Tháng 12/2026). "
    f"**Nguồn:** Cục Thống kê Việt Nam (NSO) | **Cập nhật:** {DATA_LAST_UPDATED}."
)

# 7. Khu vực Data & Methodology cuối trang
render_footer_methodology()