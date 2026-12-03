import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_categories_data
from utils.methodology import render_sidebar_methodology, render_footer_methodology

st.set_page_config(
    page_title="Inflation Insights | Vietnam Price Watch",
    page_icon="💡",
    layout="wide",
)

render_sidebar_methodology()

st.title("💡 Inflation Insights — Tổng hợp Phát hiện Phân tích Lạm phát")
st.caption(
    "Tổng hợp 7 phát hiện trọng tâm từ chuỗi dữ liệu CPI Việt Nam giai đoạn 01/2020 – 10/2026 (n = 82 tháng) | "
    "Nguồn: Thông cáo báo chí tình hình kinh tế - xã hội, Cục Thống kê Việt Nam (NSO)"
)

cat_df = load_categories_data()

# --- 4 THẺ KPI ĐIỂM NHẤN KỲ MỚI NHẤT (THÁNG 10/2026) ---
latest_date = cat_df["Date"].max()
latest_cat = cat_df[cat_df["Date"] == latest_date].copy()
latest_label = latest_date.strftime("%m/%Y")

max_mom_row = latest_cat.loc[latest_cat["MoM_Pct"].idxmax()]
min_mom_row = latest_cat.loc[latest_cat["MoM_Pct"].idxmin()]
max_yoy_row = latest_cat.loc[latest_cat["YoY_Pct"].idxmax()]

latest_cat["YTD_Pct"] = latest_cat["CPI_YTD"] - 100
max_ytd_row = latest_cat.loc[latest_cat["YTD_Pct"].idxmax()]

st.subheader(f"📌 Điểm nhấn biến động 11 nhóm hàng tại kỳ {latest_label}")
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        label=f"Tăng tháng mạnh nhất ({latest_label})",
        value=f"{max_mom_row['MoM_Pct']:+.2f}%",
        delta=f"{max_mom_row['Group_Code']} – {max_mom_row['Category_Name']}",
        delta_color="inverse",
    )
with c2:
    st.metric(
        label=f"Giảm/Tăng thấp nhất tháng ({latest_label})",
        value=f"{min_mom_row['MoM_Pct']:+.2f}%",
        delta=f"{min_mom_row['Group_Code']} – {min_mom_row['Category_Name']}",
        delta_color="normal",
    )
with c3:
    st.metric(
        label=f"Tăng cao nhất cùng kỳ ({latest_label})",
        value=f"{max_yoy_row['YoY_Pct']:+.2f}%",
        delta=f"{max_yoy_row['Group_Code']} – {max_yoy_row['Category_Name']}",
        delta_color="inverse",
    )
with c4:
    st.metric(
        label="Tăng cao nhất so với T12/2025",
        value=f"{max_ytd_row['YTD_Pct']:+.2f}%",
        delta=f"{max_ytd_row['Group_Code']} – {max_ytd_row['Category_Name']}",
        delta_color="inverse",
    )

st.divider()

# --- BIỂU ĐỒ TRỰC QUAN HÓA PHÁT HIỆN CHÍNH ---
st.subheader("📊 Trực quan hóa chênh lệch biên độ dao động & áp lực tăng giá 11 nhóm")
chart_col1, chart_col2 = st.columns(2)

stats_df = (
    cat_df.groupby(["Group_Code", "Category_Name"], as_index=False)
    .agg(
        Std_MoM=("MoM_Pct", lambda s: s.std(ddof=1)),
        Mean_YoY=("YoY_Pct", "mean"),
    )
)
latest_yoy_df = latest_cat[["Group_Code", "YoY_Pct"]].rename(columns={"YoY_Pct": "YoY_Latest"})
stats_df = stats_df.merge(latest_yoy_df, on="Group_Code")
stats_df["Label"] = stats_df["Group_Code"] + " – " + stats_df["Category_Name"]

with chart_col1:
    fig_std = px.bar(
        stats_df.sort_values("Std_MoM", ascending=True),
        x="Std_MoM",
        y="Label",
        orientation="h",
        text=stats_df.sort_values("Std_MoM", ascending=True)["Std_MoM"].map(lambda v: f"{v:.2f}%"),
        title="Biên độ dao động giá tháng (Std MoM %, 01/2020 – 10/2026)",
        labels={"Std_MoM": "Độ lệch chuẩn MoM (%)", "Label": ""},
        color="Std_MoM",
        color_continuous_scale="Blues",
    )
    fig_std.update_traces(textposition="outside")
    fig_std.update_layout(showlegend=False, coloraxis_showscale=False, height=430, margin=dict(l=10, r=45, t=45, b=20))
    st.plotly_chart(fig_std, width="stretch")

with chart_col2:
    fig_yoy = px.bar(
        stats_df.sort_values("YoY_Latest", ascending=True),
        x="YoY_Latest",
        y="Label",
        orientation="h",
        text=stats_df.sort_values("YoY_Latest", ascending=True)["YoY_Latest"].map(lambda v: f"{v:+.2f}%"),
        title=f"Tốc độ tăng CPI cùng kỳ tại {latest_label} (YoY %)",
        labels={"YoY_Latest": f"YoY {latest_label} (%)", "Label": ""},
        color="YoY_Latest",
        color_continuous_scale="Reds",
    )
    fig_yoy.update_traces(textposition="outside")
    fig_yoy.update_layout(showlegend=False, coloraxis_showscale=False, height=430, margin=dict(l=10, r=45, t=45, b=20))
    st.plotly_chart(fig_yoy, width="stretch")

st.info(
    "🛡️ **Lưu ý kiểm soát chất lượng (QA):** Chỉ số độ biến động (`Std MoM`) của nhóm **G07 – Giao thông** (`3,04%`) chịu tác động bởi các điểm biến động mạnh trong dữ liệu công bố (như `-13,86%` vào T04/2020 và `+12,85%` vào T03/2026). "
    "Đồng thời, trong năm 2026 có 7 quan sát ghi nhận chênh lệch giữa `CPI_YoY` công bố và mức biến động lũy kế từ chuỗi `CPI_MoM` (ở **G07** các tháng `T01–T05/2026` và **G09** các tháng `T09–T10/2026`). "
    "Toàn bộ số liệu được giữ nguyên theo công bố gốc của NSO và đánh dấu để đối chiếu thêm với tài liệu phương pháp luận."
)

st.divider()

# --- 7 PHÁT HIỆN PHÂN TÍCH CHUYÊN SÂU ---
st.subheader("🔍 7 Phát hiện trọng tâm giai đoạn 01/2020 – 10/2026")

insights = [
    {
        "id": "INS_01",
        "tag": "Xu hướng CPI chung",
        "title": "CPI chung giai đoạn 2020–2026 trải qua 3 pha rõ rệt và tăng tốc trở lại trong 10 tháng đầu năm 2026",
        "metrics": "YoY_Pct (%), MoM_Pct (%), Mean(YoY_Pct), So với T12/2025 (CPI_YTD)",
        "evidence": (
            "- **Toàn kỳ 01/2020–10/2026:** Lạm phát YoY bình quân đạt **3,26%**; MoM bình quân **+0,25%/tháng** (Std MoM = **0,46%**).\n"
            "- **Pha 1 (2020–2021):** YoY giảm mạnh từ đỉnh **+6,43%** (T01/2020) xuống đáy giảm phát **-0,98%** (T01/2021) sau cú giảm tháng sâu nhất **-1,54%** (T04/2020); bình quân năm 2021 chỉ đạt **1,83%**.\n"
            "- **Pha 2 (2022–2025):** YoY duy trì ổn định quanh vùng **3,15%–3,64%/năm** (2022: 3,15%; 2023: 3,27%; 2024: 3,64%; 2025: 3,31%).\n"
            "- **Pha 3 (10T/2026):** YoY bật tăng từ **+2,53%** (T01/2026) lên đỉnh **+5,60%** (T05/2026) và giữ mức **+5,09%** tại T10/2026 (bình quân 10 tháng đạt **4,58%**; tăng **+4,41%** so với T12/2025; `Base_2024 = 108,88`)."
        ),
        "interpretation": (
            "Mặt bằng giá tiêu dùng Việt Nam được kiểm soát ổn định trong 4 năm (2022–2025) nhưng chịu áp lực tăng tốc rõ rệt "
            "từ quý I/2026 đến T10/2026 (vượt ngưỡng 5% YoY trong các tháng 4, 5, 9 và 10/2026). Cần phân biệt chỉ tiêu tăng "
            "**+4,41% so với T12/2025** (`CPI_YTD`) với mức tăng **bình quân 10 tháng so với cùng kỳ** (+4,58% trên bộ dữ liệu / +4,57% theo báo cáo NSO)."
        ),
        "source": "NSO — Thông cáo báo chí tình hình kinh tế - xã hội Tháng 10 và 10 tháng năm 2026 (cùng chuỗi thông cáo tháng/năm 2020–2026) | https://www.gso.gov.vn/thong-cao-bao-chi/",
    },
    {
        "id": "INS_02",
        "tag": "So sánh 11 nhóm hàng – Biên độ dao động",
        "title": "Mức độ bất ổn giá phân hóa hơn 30 lần giữa nhóm nhạy cảm nhiên liệu/chính sách và nhóm hàng tiêu dùng ổn định",
        "metrics": "Std(MoM_Pct) — Độ lệch chuẩn tốc độ tăng giá tháng (ddof=1)",
        "evidence": (
            "- **Nhóm biến động mạnh nhất (Top 4):** **G07 – Giao thông** dẫn đầu với Std MoM = **3,04%** (hạng 1/11), tiếp theo là **G09 – Giáo dục** (**1,36%**, hạng 2), **G06 – Thuốc và dịch vụ y tế** (**1,13%**, hạng 3) và **G04 – Nhà ở, điện, nước, chất đốt và VLXD** (**0,82%**, hạng 4).\n"
            "- **Nhóm biến động trung bình:** **G01 – Hàng ăn và dịch vụ ăn uống** (**0,63%**, hạng 5), **G11 – Hàng hóa và dịch vụ khác** (**0,56%**, hạng 6), **G10 – Văn hóa, giải trí và du lịch** (**0,37%**, hạng 7).\n"
            "- **Nhóm ổn định nhất (Bottom 4):** **G08 – Thông tin và truyền thông** thấp nhất với Std MoM = **0,10%** (hạng 11/11), **G05 – Thiết bị và đồ dùng gia đình** (**0,12%**, hạng 10), **G03 – May mặc, mũ nón và giày dép** (**0,16%**, hạng 9) và **G02 – Đồ uống và thuốc lá** (**0,26%**, hạng 8)."
        ),
        "interpretation": (
            "Độ lệch chuẩn MoM của G07 (3,04%) cao gấp **30,4 lần** so với G08 (0,10%) và gấp **6,6 lần** CPI chung (0,46%). "
            "Rủi ro biến động giá ngắn hạn tập trung vào nhóm chịu tác động của giá năng lượng (G07, G04) và lộ trình điều chỉnh giá dịch vụ công (G09, G06), "
            "trong khi hàng công nghiệp tiêu dùng (G08, G05, G03) duy trì nhịp giá rất ổn định."
        ),
        "source": "NSO — Thông cáo báo chí chỉ số giá tiêu dùng các kỳ từ Tháng 01/2020 đến Tháng 10/2026 | https://www.gso.gov.vn/thong-cao-bao-chi/",
    },
    {
        "id": "INS_03",
        "tag": "So sánh 11 nhóm hàng – Xu hướng dài hạn vs. Biến động",
        "title": "Nhóm biến động mạnh nhất không phải nhóm tăng giá bình quân cao nhất: G04, G01 và G11 dẫn đầu áp lực tăng giá dài hạn",
        "metrics": "Mean(MoM_Pct) (%), Mean(YoY_Pct) (%), Std(MoM_Pct) (%)",
        "evidence": (
            "- **Top 3 nhóm tăng bình quân dài hạn cao nhất:** **G04 – Nhà ở, điện, nước, chất đốt và VLXD** đứng hạng 1/11 ở cả Mean MoM (**+0,37%/tháng**) và Mean YoY (**+4,41%**); **G01 – Hàng ăn và dịch vụ ăn uống** đứng hạng 2 Mean YoY (**+4,08%**, Mean MoM **+0,26%**); **G11 – Hàng hóa và dịch vụ khác** đứng hạng 2 Mean MoM (**+0,33%**) và hạng 3 Mean YoY (**+3,91%**).\n"
            "- **Đối chiếu với G07 – Giao thông:** Dù đứng hạng 1 về độ biến động (Std MoM = **3,04%**), G07 chỉ xếp hạng **7/11** về Mean YoY (**+2,01%**) và hạng **5/11** về Mean MoM (**+0,26%**) do các giai đoạn tăng nóng (2021–2022) bị bù trừ bởi các nhịp giảm sâu (2020 và 2023)."
        ),
        "interpretation": (
            "Áp lực lạm phát bền bỉ nhất đối với chi tiêu hộ gia đình đến từ nhóm chi phí sinh hoạt thiết yếu hàng ngày (nhà ở/điện nước G04 và lương thực/thực phẩm G01) "
            "thay vì nhóm có biên độ trồi sụt ngắn hạn lớn nhất (G07)."
        ),
        "source": "NSO — Thông cáo báo chí tình hình kinh tế - xã hội Quý IV/2020–2025 và Tháng 10/2026 | https://www.gso.gov.vn/thong-cao-bao-chi/",
    },
    {
        "id": "INS_04",
        "tag": "Nhóm biến động mạnh – Điều chỉnh theo đợt",
        "title": "G09 (Giáo dục) và G06 (Thuốc & dịch vụ y tế) biến động theo dạng 'bước nhảy' gắn với chu kỳ năm học và điều chỉnh giá dịch vụ công",
        "metrics": "MoM_Pct (%), YoY_Pct (%), Std(MoM_Pct) (%)",
        "evidence": (
            "- **G09 – Giáo dục (Std MoM = 1,36%, hạng 2/11):** Giá gần như đi ngang trong phần lớn các tháng (MoM quanh 0,00%–0,10%) nhưng bật tăng đột biến vào tháng 9 (mùa tựu trường) các năm: **+2,08%** (T09/2020), **+5,84%** (T09/2022), **+8,06%** (T09/2023), **+2,09%** (T09/2024), **+2,22%** (T09/2025), **+1,41%** (T09/2026); xen kẽ các nhịp giảm sâu khi điều chỉnh chính sách học phí như **-2,89%** (T09/2021) và **-2,93%** (T04/2024).\n"
            "- **G06 – Thuốc và dịch vụ y tế (Std MoM = 1,13%, hạng 3/11):** Giai đoạn 01/2020–10/2023 biến động cực thấp (MoM chỉ 0,01%–0,17%/tháng), sau đó xuất hiện các bước nhảy lớn vào T11/2023 (**+2,90%**), T12/2023 (**+2,15%**), T12/2024 (**+2,19%**) và đạt đỉnh **+9,47%** MoM vào T01/2025, đẩy YoY duy trì ở vùng **12,61%–14,58%** suốt T01–T11/2025 trước khi hạ nhiệt về **+1,75%** YoY tại T10/2026."
        ),
        "interpretation": (
            "Khác với biến động liên tục theo thị trường của hàng hóa tiêu dùng, biến động của G09 và G06 mang tính chất bước nhảy rời rạc (step-change), "
            "phản ánh tính chu kỳ mùa khai giảng và các đợt điều chỉnh khung giá dịch vụ giáo dục, y tế."
        ),
        "source": "NSO — Thông cáo báo chí tình hình kinh tế - xã hội Tháng 09/2022, Tháng 09/2023, Tháng 01/2025 và Tháng 10/2026 | https://www.gso.gov.vn/thong-cao-bao-chi/",
    },
    {
        "id": "INS_05",
        "tag": "Nhóm biến động mạnh – Tính mùa vụ",
        "title": "Hiệu ứng mùa vụ Tết Nguyên đán (Tháng 1–Tháng 2) tạo nhịp tăng giá lặp lại ở nhóm Hàng ăn (G01) và Đồ uống (G02)",
        "metrics": "MoM_Pct (%) theo chu kỳ tháng trong năm (Tháng 1–3)",
        "evidence": (
            "- **G01 – Hàng ăn và dịch vụ ăn uống (Std MoM = 0,63%):** Đỉnh tăng giá tháng (MoM) của **6/7 năm** quan sát rơi đúng vào tháng Tết Nguyên đán: **+2,29%** (T01/2020), **+1,61%** (T02/2021), **+1,54%** (T02/2022), **+0,82%** (T01/2023), **+1,71%** (T02/2024) và **+2,02%** (T02/2026) — ngoại lệ duy nhất là năm **2025** khi đỉnh năm rơi vào **T11/2025 (+0,95%)**, cao hơn mức tăng tháng Tết T01/2025 (**+0,74%**). Ngay sau kỳ Tết, G01 thường điều chỉnh giảm: **-0,43%** (T03/2020), **-1,46%** (T03/2021), **-0,27%** (T03/2022), **-0,58%** (T03/2023), **-0,76%** (T03/2024) và **-0,59%** (T03/2026); riêng năm 2025 duy trì đà tăng **+0,43%** vào T02/2025 trước khi hạ nhiệt nhẹ **-0,05%** vào T03/2025.\n"
            "- **Hiệu ứng đồng pha ở G02 & G10:** **G02 – Đồ uống và thuốc lá** cũng ghi nhận mức tăng cao vào dịp Tết qua các năm: **+0,65%** (T01/2020), **+0,90%** (T02/2021), **+0,57%** (T01/2022), **+1,12%** (T01/2023), **+0,80%** (T02/2024), **+0,69%** (T01/2025) và **+1,18%** (T02/2026); **G10 – Văn hóa, giải trí và du lịch** đạt đỉnh MoM toàn chuỗi **+1,36%** vào T02/2026."
        ),
        "interpretation": (
            "Nhu cầu tiêu dùng lương thực, thực phẩm, ăn uống ngoài gia đình, đồ uống và du lịch tăng cao dịp Tết Nguyên đán (dịch chuyển giữa Tháng 1 và Tháng 2 âm lịch) "
            "là quy luật mùa vụ bền vững nhất làm đẩy CPI chung đầu năm tăng cao và thường hạ nhiệt vào tháng 3."
        ),
        "source": "NSO — Thông cáo báo chí tình hình kinh tế - xã hội Quý I các năm 2020–2026 | https://www.gso.gov.vn/thong-cao-bao-chi/",
    },
    {
        "id": "INS_06",
        "tag": "Nhóm có xu hướng giảm/ổn định đáng chú ý",
        "title": "G08 (Thông tin và truyền thông) là nhóm duy nhất giảm phát bình quân dài hạn và ổn định nhất trong rổ CPI",
        "metrics": "Mean(MoM_Pct) (%), Mean(YoY_Pct) (%), Std(MoM_Pct) (%), Base_2024",
        "evidence": (
            "- **Giảm phát bình quân dài hạn:** G08 là nhóm duy nhất trong 11 nhóm hàng có tốc độ tăng bình quân âm cả theo tháng lẫn theo năm: Mean MoM = **-0,04%/tháng** (hạng 11/11) và Mean YoY = **-0,56%** (hạng 11/11).\n"
            "- **Chuỗi giảm kéo dài:** Trong **75/82 tháng** quan sát (liên tục từ T01/2020 đến T03/2026), tốc độ tăng cùng kỳ YoY của G08 nằm dưới 0%, chạm đáy **-1,51%** vào T04/2024 (và mức giảm tháng sâu nhất **-0,30%** vào T11/2024).\n"
            "- **Diễn biến năm 2026:** Từ T04/2026 đến T10/2026, G08 mới chuyển sang vùng dương nhẹ (đỉnh **+0,50%** YoY tại T08/2026; đạt **+0,12%** YoY và **+0,16%** so với T12/2025 tại T10/2026), với `Base_2024 = 100,37` điểm — mức tăng tích lũy so với gốc 2024 thấp nhất toàn bộ 11 nhóm."
        ),
        "interpretation": (
            "Nhóm Thông tin và truyền thông đóng vai trò 'neo giảm phát' tự nhiên trong rổ hàng hóa tiêu dùng nhờ tiến bộ công nghệ, "
            "cạnh tranh cước viễn thông và xu hướng giảm giá thiết bị điện tử theo vòng đời sản phẩm."
        ),
        "source": "NSO — Thông cáo báo chí tình hình kinh tế - xã hội Tháng 04/2024, Tháng 11/2024 và Tháng 10/2026 | https://www.gso.gov.vn/thong-cao-bao-chi/",
    },
    {
        "id": "INS_07",
        "tag": "Nhóm có xu hướng tăng đáng chú ý trong năm 2026",
        "title": "Đà tăng giá năm 2026 lan rộng sang nhiều nhóm thiết yếu: G04, G11, G02 và G05 đều tăng cao hơn rõ rệt so với bình quân 2020–2026",
        "metrics": "YoY_T10_2026_Pct (%), So với T12/2025 (%), Base_2024",
        "evidence": (
            "- Ngoại trừ **G07 – Giao thông** (**+15,57%** YoY tại T10/2026, hạng 1 — có lưu ý QA về 5 quan sát chênh lệch giữa `CPI_YoY` công bố và lũy kế 12 tháng `CPI_MoM` trong giai đoạn T01–T05/2026), có **4 nhóm hàng thiết yếu** ghi nhận mức tăng YoY tại T10/2026 vượt xa bình quân giai đoạn 2020–2026:\n"
            "  1. **G04 – Nhà ở, điện, nước, chất đốt và VLXD:** YoY T10/2026 đạt **+6,50%** (hạng 2/11, cao hơn TB 4,41%; từng đạt đỉnh **+8,19%** tại T05/2026; tăng **+6,55%** so với T12/2025; `Base_2024 = 113,53`).\n"
            "  2. **G11 – Hàng hóa và dịch vụ khác:** YoY T10/2026 đạt **+5,65%** (hạng 3/11, so với TB 3,91%; tăng **+5,14%** so với T12/2025; `Base_2024 = 111,75`).\n"
            "  3. **G02 – Đồ uống và thuốc lá:** YoY T10/2026 đạt **+4,40%** (hạng 4/11 — mức đỉnh cao nhất toàn chuỗi 82 tháng, so với TB 2,58%; tăng **+4,23%** so với T12/2025).\n"
            "  4. **G05 – Thiết bị và đồ dùng gia đình:** YoY T10/2026 đạt **+3,24%** (hạng 6/11 — gấp gần 2 lần TB 1,65%; tăng **+2,91%** so với T12/2025).\n"
            "- **Đối chiếu với G01 – Hàng ăn và dịch vụ ăn uống:** Duy trì vùng tăng cao **4,44%–5,28%** suốt T02–T09/2026 trước khi hạ nhiệt về **+3,58%** tại T10/2026 (thấp hơn mức bình quân 4,08% toàn kỳ; tăng **+1,84%** so với T12/2025)."
        ),
        "interpretation": (
            "Lạm phát năm 2026 không chỉ đến từ một nhóm đơn lẻ mà mang tính lan tỏa trên diện rộng từ nhà ở/điện nước, dịch vụ cá nhân đến đồ uống và đồ dùng gia đình, "
            "đẩy mức giá tích lũy so với bình quân năm 2024 (`Base_2024`) của nhiều nhóm lên vùng 107–114 điểm. "
            "*(Do chưa có quyền số mới kỳ gốc 2024, nghiên cứu không quy đổi thứ hạng tốc độ tăng thành mức đóng góp vào CPI chung năm 2026).*"
        ),
        "source": "NSO — Thông cáo báo chí tình hình kinh tế - xã hội Tháng 05/2026 và Tháng 10/2026 | https://www.gso.gov.vn/thong-cao-bao-chi/",
    },
]

for item in insights:
    with st.container(border=True):
        st.markdown(f"#### `{item['id']}` · **{item['title']}**")
        st.caption(f"🏷️ Nhóm phân tích: **{item['tag']}** | 📐 Chỉ tiêu: `{item['metrics']}`")
        col_left, col_right = st.columns([1.35, 1])
        with col_left:
            st.markdown("**📊 Số liệu chứng minh:**")
            st.markdown(item["evidence"])
        with col_right:
            st.markdown("**💡 Diễn giải kinh tế:**")
            st.markdown(item["interpretation"])
        st.caption(f"📚 **Nguồn dữ liệu:** {item['source']}")

st.divider()
render_footer_methodology()