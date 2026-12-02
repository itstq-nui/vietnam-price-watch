import streamlit as st
import plotly.express as px
from utils.data_loader import load_categories_data
from utils.methodology import render_sidebar_methodology, render_footer_methodology, DATA_LAST_UPDATED

# 1. Cấu hình trang
st.set_page_config(
    page_title="Vietnam Price Watch | Category Comparison",
    page_icon="📈",
    layout="wide"
)

# 2. Tải dữ liệu
df_cats = load_categories_data()
df_cats["Label"] = df_cats["Group_Code"] + " - " + df_cats["Category_Name"]

st.title("📈 So sánh biến động giữa 11 nhóm hàng hóa & dịch vụ")
st.markdown("Khám phá sự phân hóa tốc độ tăng giá và mức độ biến động giữa 11 nhóm hàng tiêu dùng chính.")
st.divider()

# 3. Bộ lọc tương tác trên Sidebar
st.sidebar.header("Bộ lọc so sánh nhóm hàng")

all_labels = sorted(df_cats["Label"].unique())
default_labels = [lbl for lbl in all_labels if lbl.startswith(("G01 -", "G04 -", "G07 -", "G09 -"))]

selected_labels = st.sidebar.multiselect(
    "1. Chọn một hoặc nhiều nhóm hàng:",
    options=all_labels,
    default=default_labels
)

min_year = int(df_cats["Year"].min())
max_year = int(df_cats["Year"].max())
year_range = st.sidebar.slider(
    "2. Chọn khoảng năm:",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

metric_radio = st.sidebar.radio(
    "3. Chọn chỉ tiêu phân tích:",
    options=["YoY (%) - So với cùng kỳ", "MoM (%) - So với tháng trước"]
)

render_sidebar_methodology()

col_name = "YoY_Pct" if "YoY" in metric_radio else "MoM_Pct"
unit_label = "YoY (%)" if col_name == "YoY_Pct" else "MoM (%)"

df_filtered = df_cats[
    (df_cats["Year"] >= year_range[0]) &
    (df_cats["Year"] <= year_range[1])
].copy()

if df_filtered.empty:
    st.warning("Không có dữ liệu trong khoảng thời gian đã chọn.")
    st.stop()

# 4. Biểu đồ 1: Biểu đồ đường so sánh diễn biến các nhóm
st.subheader(f"1. So sánh diễn biến {unit_label} theo thời gian")

if not selected_labels:
    st.warning("Vui lòng chọn ít nhất 1 nhóm hàng ở thanh bên trái để hiển thị biểu đồ đường.")
else:
    df_line = df_filtered[df_filtered["Label"].isin(selected_labels)]
    fig_line = px.line(
        df_line,
        x="Date",
        y=col_name,
        color="Label",
        labels={"Date": "Thời gian", col_name: unit_label, "Label": "Nhóm hàng"},
        title=f"Xu hướng {unit_label} của các nhóm được chọn ({df_line['Date'].min().strftime('%m/%Y')} – {df_line['Date'].max().strftime('%m/%Y')})"
    )
    fig_line.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.6)
    fig_line.update_layout(
        hovermode="x unified",
        height=440,
        legend=dict(orientation="h", yanchor="bottom", y=-0.42, xanchor="left", x=0)
    )
    st.plotly_chart(fig_line, width="stretch")

st.divider()

# 5. Biểu đồ 2: Biểu đồ thanh ngang so sánh mức tăng hoặc độ biến động giữa 11 nhóm
st.subheader("2. So sánh mức tăng và độ biến động giữa 11 nhóm (Biểu đồ thanh)")

bar_mode = st.radio(
    "Chọn góc nhìn so sánh 11 nhóm:",
    options=[
        f"Mức {unit_label} tại kỳ mới nhất trong khoảng lọc",
        "Độ biến động hàng tháng (Độ lệch chuẩn MoM % trong khoảng lọc)"
    ],
    horizontal=True
)

if "kỳ mới nhất" in bar_mode:
    latest_dt = df_filtered["Date"].max()
    latest_str = latest_dt.strftime("%m/%Y")
    df_bar = df_filtered[df_filtered["Date"] == latest_dt].sort_values(col_name, ascending=True).copy()
    df_bar["Trạng thái"] = df_bar[col_name].apply(lambda x: "Tăng (+)" if x >= 0 else "Giảm (-)")
    fig_bar = px.bar(
        df_bar,
        x=col_name,
        y="Label",
        orientation="h",
        color="Trạng thái",
        color_discrete_map={"Tăng (+)": "#EF553B", "Giảm (-)": "#00CC96"},
        text=col_name,
        labels={col_name: unit_label, "Label": ""},
        title=f"So sánh {unit_label} của 11 nhóm tại kỳ {latest_str}"
    )
    fig_bar.update_traces(texttemplate="%{text:+.2f}%", textposition="outside")
else:
    df_std = (
        df_filtered.groupby("Label")["MoM_Pct"]
        .std(ddof=1)
        .reset_index(name="Std_MoM")
        .sort_values("Std_MoM", ascending=True)
    )
    fig_bar = px.bar(
        df_std,
        x="Std_MoM",
        y="Label",
        orientation="h",
        text="Std_MoM",
        color_discrete_sequence=["#2b5c8f"],
        labels={"Std_MoM": "Độ lệch chuẩn MoM (%)", "Label": ""},
        title=f"Độ biến động tốc độ tăng giá tháng (Std MoM %) giai đoạn {year_range[0]}–{year_range[1]}"
    )
    fig_bar.update_traces(texttemplate="%{text:.2f}%", textposition="outside")

fig_bar.update_layout(height=470, showlegend=False, margin=dict(r=60))
st.plotly_chart(fig_bar, width="stretch")

st.divider()

# 6. Biểu đồ 3: Heatmap 11 nhóm giãn trục thời gian
st.subheader("3. Bản đồ nhiệt (Heatmap) nhận diện giai đoạn biến động")

hm_col_ctrl1, hm_col_ctrl2 = st.columns([1, 2])
with hm_col_ctrl1:
    hm_metric = st.radio("Chỉ tiêu Heatmap:", ["YoY (%)", "MoM (%)"], horizontal=True)
with hm_col_ctrl2:
    hm_stage = st.selectbox(
        "Lọc giai đoạn hiển thị trên Heatmap:",
        [
            "Theo bộ lọc năm bên trái",
            "Giai đoạn 2025 – 10/2026 (Gần đây)",
            "Giai đoạn 2022 – 2024",
            "Giai đoạn 2020 – 2021 (COVID-19)"
        ]
    )

hm_col_name = "YoY_Pct" if hm_metric == "YoY (%)" else "MoM_Pct"
df_hm = df_filtered.copy() if hm_stage == "Theo bộ lọc năm bên trái" else df_cats.copy()

if hm_stage == "Giai đoạn 2025 – 10/2026 (Gần đây)":
    df_hm = df_hm[df_hm["Year"] >= 2025]
elif hm_stage == "Giai đoạn 2022 – 2024":
    df_hm = df_hm[(df_hm["Year"] >= 2022) & (df_hm["Year"] <= 2024)]
elif hm_stage == "Giai đoạn 2020 – 2021 (COVID-19)":
    df_hm = df_hm[df_hm["Year"] <= 2021]

df_hm["Period"] = df_hm["Date"].dt.strftime("%Y-%m")
pivot_hm = df_hm.pivot(index="Label", columns="Period", values=hm_col_name).sort_index(ascending=False)

fig_hm = px.imshow(
    pivot_hm,
    labels=dict(x="Thời gian", y="", color=hm_metric),
    color_continuous_scale="RdYlBu_r",
    color_continuous_midpoint=0,
    aspect="auto",
    title=f"Heatmap {hm_metric} của 11 nhóm ({df_hm['Date'].min().strftime('%m/%Y')} – {df_hm['Date'].max().strftime('%m/%Y')})"
)
tick_step = 6 if len(pivot_hm.columns) > 40 else 2
fig_hm.update_xaxes(tickmode="array", tickvals=list(pivot_hm.columns)[::tick_step], tickangle=-30)
fig_hm.update_layout(height=470)
st.plotly_chart(fig_hm, width="stretch")

st.divider()

# 7. Bảng số liệu cụ thể bên dưới biểu đồ
st.subheader("4. Bảng số liệu chi tiết theo nhóm hàng và thời gian")

target_labels = selected_labels if selected_labels else all_labels
table_df = df_filtered[df_filtered["Label"].isin(target_labels)].copy()
table_df["Kỳ quan sát"] = table_df["Date"].dt.strftime("%m/%Y")

cols_show = ["Kỳ quan sát", "Group_Code", "Category_Name", "MoM_Pct", "YoY_Pct", "CPI_MoM", "CPI_YoY", "CPI_YTD", "Base_2024"]
rename_map = {
    "Group_Code": "Mã nhóm",
    "Category_Name": "Tên nhóm hàng hóa, dịch vụ",
    "MoM_Pct": "MoM (%)",
    "YoY_Pct": "YoY (%)",
    "CPI_MoM": "CPI MoM",
    "CPI_YoY": "CPI YoY",
    "CPI_YTD": "CPI YTD (2026)",
    "Base_2024": "Base 2024 (2026)"
}

table_clean = table_df[cols_show].rename(columns=rename_map).sort_values(["Kỳ quan sát", "Mã nhóm"], ascending=[False, True])

st.dataframe(
    table_clean.style.format({
        "MoM (%)": "{:+.2f}",
        "YoY (%)": "{:+.2f}",
        "CPI MoM": "{:.2f}",
        "CPI YoY": "{:.2f}",
        "CPI YTD (2026)": "{:.2f}",
        "Base 2024 (2026)": "{:.2f}"
    }, na_rep="—"),
    width="stretch",
    hide_index=True
)

st.download_button(
    label="📥 Tải bảng số liệu đang lọc (.CSV)",
    data=table_clean.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig"),
    file_name=f"vietnam_cpi_comparison_{year_range[0]}_{year_range[1]}.csv",
    mime="text/csv"
)

st.caption(f"📌 **Nguồn:** Cục Thống kê Việt Nam (NSO) | **Cập nhật:** {DATA_LAST_UPDATED}. Dấu `—` biểu thị chỉ tiêu không công bố trong giai đoạn tương ứng.")
render_footer_methodology()