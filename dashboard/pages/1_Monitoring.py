import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

DASHBOARD_DIR = Path(__file__).resolve().parents[1]

if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from utils import (
    get_monitoring_data,
    get_campaign_summary,
    get_channel_summary,
)

NAVY = "#062747"
BLUE = "#0866C6"
LIGHT_BLUE = "#4C91F7"
ORANGE = "#FFB653"
BACKGROUND = "#F4F7FB"
BORDER = "#E8EDF3"
MUTED = "#778497"

st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {BACKGROUND};
        }}

        [data-testid="stMainBlockContainer"] {{
            max-width: 1500px;
            padding-top: 0.5rem;
            padding-bottom: 2rem;
        }}

        h1, h2, h3 {{
            color: {NAVY};
        }}

        h2 {{
            font-size: 17px !important;
            font-weight: 700 !important;
        }}

        h3 {{
            font-size: 14px !important;
            font-weight: 700 !important;
        }}

        div[data-testid="stMetric"] {{
            background-color: #FFFFFF;
            border: 1px solid {BORDER};
            border-radius: 11px;
            padding: 14px;
            min-height: 100px;
            box-shadow: 0 2px 7px rgba(0,0,0,0.025);
        }}

        div[data-testid="stMetricLabel"] {{
            color: #526174;
            font-size: 11px;
            font-weight: 600;
        }}

        div[data-testid="stMetricValue"] {{
            color: {NAVY};
            font-size: 23px;
            font-weight: 750;
        }}

        .section-caption {{
            color: {MUTED};
            font-size: 11px;
            margin-top: -7px;
            margin-bottom: 8px;
        }}

        div[data-testid="stPlotlyChart"] {{
            background-color: #FFFFFF;
            border: 1px solid {BORDER};
            border-radius: 11px;
            padding: 5px;
        }}

        .st-key-trend-card,
        .st-key-campaign-card,
        .st-key-media-card,
        .st-key-contribution-card,
        .st-key-detail-card {{
            background-color: #FFFFFF;
            border: 1px solid {BORDER};
            border-radius: 11px;
            padding: 12px;
            box-shadow: 0 2px 7px rgba(0,0,0,0.025);
        }}

        .st-key-trend-card div[data-testid="stPlotlyChart"],
        .st-key-campaign-card div[data-testid="stPlotlyChart"],
        .st-key-media-card div[data-testid="stPlotlyChart"] {{
            background-color: transparent;
            border: none;
            padding: 0;
        }}

        .st-key-detail-card div[data-testid="stDataFrame"] {{
            background-color: transparent;
            border: none;
        }}

        div[data-testid="stDataFrame"] {{
            background-color: #FFFFFF;
            border-radius: 10px;
        }}

        hr {{
            border-color: {BORDER};
        }}

        @media (max-width: 900px) {{
            div[data-testid="stMetricValue"] {{
                font-size: 18px;
            }}
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# MENGAMBIL DATA DARI DATA WAREHOUSE
try:
    monitoring_data = get_monitoring_data()
    campaign_summary = get_campaign_summary()
    channel_summary = get_channel_summary()

except Exception as error:
    st.error(f"Gagal mengambil data dari Data Warehouse: {error}")
    st.stop()


if monitoring_data.empty:
    st.warning("Data monitoring belum tersedia.")
    st.stop()

# PERSIAPAN DATA
monitoring_data = monitoring_data.copy()
campaign_summary = campaign_summary.copy()
channel_summary = channel_summary.copy()

monitoring_data["Tanggal"] = pd.to_datetime(
    monitoring_data["Tanggal"],
    errors="coerce",
)

monitoring_data["Total_Opening"] = pd.to_numeric(
    monitoring_data["Total_Opening"],
    errors="coerce",
).fillna(0)

monitoring_data = monitoring_data.dropna(subset=["Tanggal"])

monitoring_data["Tahun"] = monitoring_data["Tanggal"].dt.year

monitoring_data["Bulan"] = monitoring_data["Tanggal"].dt.month

if monitoring_data.empty:
    st.warning("Tidak ada data tanggal yang valid.")
    st.stop()


if not campaign_summary.empty:

    campaign_summary["Total_Opening"] = pd.to_numeric(
        campaign_summary["Total_Opening"],
        errors="coerce",
    ).fillna(0)

    campaign_summary = (
        campaign_summary.groupby(
            "Nama_Campaign",
            as_index=False,
        )["Total_Opening"]
        .sum()
        .sort_values(
            "Total_Opening",
            ascending=False,
        )
    )


if not channel_summary.empty:

    channel_summary["Total_Opening"] = pd.to_numeric(
        channel_summary["Total_Opening"],
        errors="coerce",
    ).fillna(0)

    channel_summary["Nama_Media"] = (
        channel_summary["Nama_Media"].astype(str).str.strip()
    )

    channel_summary = channel_summary.groupby(
        "Nama_Media",
        as_index=False,
    )["Total_Opening"].sum()

# PERIODE DAN TOTAL PEMBUKAAN
tanggal_awal = monitoring_data["Tanggal"].min()
tanggal_akhir = monitoring_data["Tanggal"].max()

total_opening = int(monitoring_data["Total_Opening"].sum())

total_campaign = (
    int(campaign_summary["Nama_Campaign"].nunique())
    if not campaign_summary.empty
    else 0
)

# PERHITUNGAN MEDIA
livin_total = 0
web_total = 0

if not channel_summary.empty:

    media_values = channel_summary.set_index("Nama_Media")["Total_Opening"]

    livin_total = int(media_values.get("Livin", 0))

    web_total = int(media_values.get("Web", 0))


livin_percentage = livin_total / total_opening * 100 if total_opening > 0 else 0

web_percentage = web_total / total_opening * 100 if total_opening > 0 else 0



# CAMPAIGN PERFORMANCE DAN CONTRIBUTION
if not campaign_summary.empty:

    top_campaign = campaign_summary.iloc[0]

    top_campaign_name = str(top_campaign["Nama_Campaign"])

    top_campaign_total = int(top_campaign["Total_Opening"])

    top_campaign_percentage = (
        top_campaign_total / total_opening * 100 if total_opening > 0 else 0
    )

else:

    top_campaign_name = "-"
    top_campaign_total = 0
    top_campaign_percentage = 0



# ACQUISITION GROWTH
growth_percentage = None

available_years = sorted(monitoring_data["Tahun"].dropna().unique())

if len(available_years) >= 2:

    latest_year = int(available_years[-1])
    previous_year = latest_year - 1

    latest_data = monitoring_data[monitoring_data["Tahun"] == latest_year].copy()

    previous_data = monitoring_data[monitoring_data["Tahun"] == previous_year].copy()

    if not latest_data.empty and not previous_data.empty:

        latest_date = latest_data["Tanggal"].max()

        latest_cutoff = (
            latest_date.month,
            latest_date.day,
        )

        previous_data = previous_data[
            previous_data["Tanggal"].apply(
                lambda date: (
                    date.month,
                    date.day,
                )
                <= latest_cutoff
            )
        ]

        latest_total = int(latest_data["Total_Opening"].sum())

        previous_total = int(previous_data["Total_Opening"].sum())

        if previous_total > 0:

            growth_percentage = ((latest_total - previous_total) / previous_total) * 100

# KPI DASHBOARD
kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

with kpi1:

    st.metric(
        "Customer Acquisition",
        f"{total_opening:,}",
        help="Total rekening yang berhasil dibuka.",
    )

with kpi2:

    st.metric(
        "Acquisition Growth",
        (f"{growth_percentage:+.1f}%" if growth_percentage is not None else "N/A"),
        help=(
            "Perbandingan pembukaan rekening "
            "pada periode kalender yang sama "
            "antara dua tahun terakhir."
        ),
    )

with kpi3:

    st.metric(
        "Campaign Performance",
        f"{top_campaign_total:,}",
        help=(f"Campaign dengan pembukaan tertinggi: " f"{top_campaign_name}."),
    )

with kpi4:

    st.metric(
        "Campaign Contribution",
        f"{top_campaign_percentage:.1f}%",
        help=(
            f"Kontribusi campaign {top_campaign_name} "
            "terhadap total pembukaan rekening."
        ),
    )

with kpi5:

    st.metric(
        "Channel Acquisition",
        f"{livin_percentage:.1f}%",
        help=(
            f"Livin: {livin_total:,} rekening "
            f"({livin_percentage:.2f}%). "
            f"Web: {web_total:,} rekening "
            f"({web_percentage:.2f}%)."
        ),
    )

# TREN PEMBUKAAN DAN PERFORMA CAMPAIGN
col1, col2 = st.columns(2, gap="small")

# TREN PEMBUKAAN REKENING
with col1:

    with st.container(key="trend-card"):

        st.markdown("### Tren Pembukaan Rekening Tabungan NOW")

        st.markdown(
            """
            <div class="section-caption">
                Perbandingan pembukaan rekening bulanan
                berdasarkan tahun
            </div>
            """,
            unsafe_allow_html=True,
        )

        trend_data = monitoring_data.groupby(
            ["Tahun", "Bulan"],
            as_index=False,
        )["Total_Opening"].sum()

        month_names = {
            1: "Jan",
            2: "Feb",
            3: "Mar",
            4: "Apr",
            5: "Mei",
            6: "Jun",
            7: "Jul",
            8: "Agu",
            9: "Sep",
            10: "Okt",
            11: "Nov",
            12: "Des",
        }

        month_order = list(month_names.values())

        trend_data["Nama_Bulan"] = trend_data["Bulan"].map(month_names)

        trend_data["Tahun"] = trend_data["Tahun"].astype(str)

        year_colors = {
            "2022": LIGHT_BLUE,
            "2023": ORANGE,
            "2024": NAVY,
        }

        fig_trend = px.line(
            trend_data,
            x="Nama_Bulan",
            y="Total_Opening",
            color="Tahun",
            markers=True,
            category_orders={
                "Nama_Bulan": month_order,
                "Tahun": ["2022", "2023", "2024"],
            },
            color_discrete_map=year_colors,
            labels={
                "Nama_Bulan": "",
                "Total_Opening": "Jumlah Pembukaan",
                "Tahun": "",
            },
        )

        fig_trend.update_traces(
            line=dict(width=2.5),
            marker=dict(size=5),
        )

        fig_trend.update_layout(
            template="plotly_white",
            height=310,
            margin=dict(
                l=15,
                r=15,
                t=35,
                b=15,
            ),
            legend=dict(
                orientation="h",
                y=1.12,
                x=1,
                xanchor="right",
            ),
            hovermode="x unified",
            plot_bgcolor="white",
            paper_bgcolor="white",
        )

        fig_trend.update_xaxes(
            showgrid=False,
            categoryorder="array",
            categoryarray=month_order,
        )

        fig_trend.update_yaxes(
            gridcolor=BORDER,
            zeroline=False,
        )

        st.plotly_chart(
            fig_trend,
            use_container_width=True,
            config={"displayModeBar": False},
        )

# PEMBUKAAN BERDASARKAN CAMPAIGN
with col2:

    with st.container(key="campaign-card"): 

        st.markdown("### Pembukaan Rekening Berdasarkan Campaign")

        st.markdown(
            """
            <div class="section-caption">
                Lima campaign dengan jumlah pembukaan
                rekening tertinggi
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not campaign_summary.empty:

            top_campaigns = campaign_summary.head(5).copy()

            fig_campaign = px.bar(
                top_campaigns,
                x="Nama_Campaign",
                y="Total_Opening",
                text="Total_Opening",
                labels={
                    "Total_Opening": "Jumlah Pembukaan",
                    "Nama_Campaign": "",
                },
                color_discrete_sequence=[BLUE],
            )

            fig_campaign.update_traces(
                texttemplate="%{text:,.0f}",
                textposition="outside",
                cliponaxis=False,
            )

            fig_campaign.update_layout(
                template="plotly_white",
                height=310,
                margin=dict(
                    l=10,
                    r=15,
                    t=20,
                    b=35,
                ),
                showlegend=False,
                plot_bgcolor="white",
                paper_bgcolor="white",
            )

            fig_campaign.update_xaxes(
                showgrid=False,
                tickangle=0,
            )

            fig_campaign.update_yaxes(
                showgrid=True,
                gridcolor=BORDER,
            )

            st.plotly_chart(
                fig_campaign,
                use_container_width=True,
                config={"displayModeBar": False}
            )

        else:

            st.info("Data campaign tidak tersedia.")

# MEDIA DAN KONTRIBUSI CAMPAIGN
col3, col4 = st.columns(
    [0.9, 1.1],
    gap="small",
)

# DISTRIBUSI MEDIA PEMBUKAAN
with col3:

    with st.container(key="media-card"): 

        st.markdown("### Pembukaan Rekening Berdasarkan Media")

        st.markdown(
            """
            <div class="section-caption">
                Distribusi pembukaan melalui Livin dan Web
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not channel_summary.empty:

            media_chart = channel_summary[channel_summary["Total_Opening"] > 0].copy()

            fig_media = px.pie(
                media_chart,
                names="Nama_Media",
                values="Total_Opening",
                hole=0.62,
                color="Nama_Media",
                color_discrete_map={
                    "Livin": BLUE,
                    "Web": ORANGE,
                },
            )

            fig_media.update_traces(
                textinfo="none",
                hovertemplate=(
                    "%{label}<br>"
                    "%{value:,.0f} rekening<br>"
                    "%{percent}"
                    "<extra></extra>"
                ),
            )

            fig_media.add_annotation(
                text=(
                    f"<b>{total_opening:,}</b>"
                    "<br><span style='font-size:10px'>Rekening</span>"
                ),
                showarrow=False,
                font=dict(
                    size=19,
                    color=NAVY,
                ),
            )

            fig_media.update_layout(
                template="plotly_white",
                height=260,
                margin=dict(
                    l=5,
                    r=5,
                    t=10,
                    b=10,
                ),
                showlegend=True,
                legend=dict(
                    orientation="h",
                    y=-0.05,
                    x=0.5,
                    xanchor="center",
                ),
            )

            st.plotly_chart(
                fig_media,
                use_container_width=True,
                config={"displayModeBar": False}
            )

            media_col1, media_col2 = st.columns(2)

            with media_col1:

                st.metric(
                    "Livin by Mandiri",
                    f"{livin_percentage:.1f}%",
                    f"{livin_total:,} rekening",
                )

            with media_col2:

                st.metric(
                    "Web Portal",
                    f"{web_percentage:.1f}%",
                    f"{web_total:,} rekening",
                )

        else:

            st.info("Data media tidak tersedia.")

# KONTRIBUSI CAMPAIGN
with col4:

    with st.container(key="contribution-card"): 

        st.markdown("### Kontribusi Campaign terhadap Total Pembukaan")

        st.markdown(
            """
            <div class="section-caption">
                Persentase kontribusi campaign marketing
                terhadap seluruh pembukaan rekening
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not campaign_summary.empty and total_opening > 0:

            contribution_data = campaign_summary.copy()

            contribution_data["Persentase"] = (
                contribution_data["Total_Opening"] / total_opening
            ) * 100

            contribution_data = contribution_data.sort_values(
                "Total_Opening",
                ascending=False,
            )

            top_four = contribution_data.head(4)

            other_campaigns = contribution_data.iloc[4:]

            contribution_rows = []

            for _, row in top_four.iterrows():

                contribution_rows.append(
                    {
                        "Nama_Campaign": row["Nama_Campaign"],
                        "Total_Opening": int(row["Total_Opening"]),
                        "Persentase": float(row["Persentase"]),
                    }
                )

            if not other_campaigns.empty:

                other_total = int(other_campaigns["Total_Opening"].sum())

                other_percentage = (other_total / total_opening) * 100

                contribution_rows.append(
                    {
                        "Nama_Campaign": (f"Lainnya " f"({len(other_campaigns)} Campaign)"),
                        "Total_Opening": other_total,
                        "Persentase": other_percentage,
                    }
                )

            for row in contribution_rows:

                label_col, value_col = st.columns([3, 1])

                with label_col:

                    st.markdown(f"**{row['Nama_Campaign']}**")

                with value_col:

                    st.markdown(f"**{row['Persentase']:.1f}%**")

                st.progress(
                    min(
                        max(
                            row["Persentase"] / 100,
                            0.0,
                        ),
                        1.0,
                    )
                )

                st.caption(f"{row['Total_Opening']:,} rekening")

            st.divider()

            st.caption(
                f"Total pembukaan: {total_opening:,} rekening "
                f"| Seluruh campaign: {total_campaign}"
            )

        else:

            st.info("Data kontribusi campaign tidak tersedia.")

# DETAIL PEMBUKAAN REKENING PER CAMPAIGN
with st.container(key="detail-card"):
    st.markdown("### Detail Pembukaan Rekening per Campaign")

    st.markdown(
        """
        <div class="section-caption">
            Seluruh campaign berdasarkan jumlah pembukaan rekening
            per tahun dan kontribusinya terhadap total pembukaan
        </div>
        """,
        unsafe_allow_html=True,
    )


    campaign_yearly = monitoring_data.groupby(
        ["Nama_Campaign", "Tahun"],
        as_index=False,
    )["Total_Opening"].sum()


    campaign_pivot = campaign_yearly.pivot(
        index="Nama_Campaign",
        columns="Tahun",
        values="Total_Opening",
    ).fillna(0)


    year_columns = sorted(monitoring_data["Tahun"].dropna().unique())


    campaign_pivot = campaign_pivot.reindex(
        columns=year_columns,
        fill_value=0,
    )


    campaign_pivot["Total Pembukaan"] = campaign_pivot[year_columns].sum(axis=1)


    campaign_pivot = campaign_pivot.sort_values(
        "Total Pembukaan",
        ascending=False,
    )


    if total_opening > 0:

        campaign_pivot["Kontribusi (%)"] = (
            campaign_pivot["Total Pembukaan"] / total_opening
        ) * 100

    else:

        campaign_pivot["Kontribusi (%)"] = 0


    display_table = campaign_pivot.reset_index()

    display_table = display_table.rename(
        columns={year: str(int(year)) for year in year_columns}
    )

    for year in year_columns:

        column = str(int(year))

        display_table[column] = (
            display_table[column]
            .round(0)
            .astype(int)
            .map(lambda value: (f"{value:,}" if value > 0 else "–"))
        )

    display_table["Total Pembukaan"] = (
        display_table["Total Pembukaan"]
        .round(0)
        .astype(int)
        .map(lambda value: f"{value:,}")
    )

    display_table["Kontribusi (%)"] = display_table["Kontribusi (%)"].map(
        lambda value: f"{value:.1f}%"
    )


    display_table = display_table.rename(
        columns={
            "Nama_Campaign": "Campaign Marketing",
        }
    )

    total_row = {
        "Campaign Marketing": "TOTAL",
    }

    for year in year_columns:

        year_column = str(int(year))

        total_year = int(
            monitoring_data.loc[
                monitoring_data["Tahun"] == year,
                "Total_Opening",
            ].sum()
        )

        total_row[year_column] = f"{total_year:,}"


    total_row["Total Pembukaan"] = f"{total_opening:,}"

    total_row["Kontribusi (%)"] = "100.0%"


    display_table = pd.concat(
        [
            display_table,
            pd.DataFrame([total_row]),
        ],
        ignore_index=True,
    )


    st.table(
        display_table,
        hide_index=True,
        height=450,
    )
