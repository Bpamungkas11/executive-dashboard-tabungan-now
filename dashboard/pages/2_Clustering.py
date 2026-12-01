import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import sys
import io
from pathlib import Path

DASHBOARD_DIR = Path(__file__).resolve().parents[1]
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import (
    silhouette_score,
    davies_bouldin_score,
    pairwise_distances,
)
from utils import get_campaign_clustering_data

# KONFIGURASI HALAMAN
st.markdown(
    """
    <style>
        /* Background halaman */
        .stApp {
            background: #F4F7FB;
        }

        h1, h2, h3, h4, label {
            color: #08294A;
        }

        /* Kartu ringkasan */
        div[data-testid="stMetric"] {
            background: #FFFFFF !important;
            border: 1px solid #E8EDF3 !important;
            border-radius: 12px !important;
            padding: 12px 16px !important;
            min-height: 94px;
        }

        div[data-testid="stMetricLabel"] {
            color: #526071;
            font-size: 12px;
        }

        div[data-testid="stMetricValue"] {
            color: #071D35;
            font-size: 29px;
            font-weight: 700;
        }

        /* CARD JUMLAH CLUSTER - MENYAMAKAN TAMPILAN JUMLAH CAMPAIGN */
        .st-key-kpi_kmeans button,
        .st-key-kpi_clara button {
            width: 100% !important;
            min-height: 94px !important;
            height: 94px !important;
            padding: 12px 16px !important;
            display: flex !important;
            align-items: flex-start !important;
            justify-content: center !important;
            text-align: left !important;
            background: #FFFFFF !important;
            border: 1px solid #E8EDF3 !important;
            border-radius: 12px !important;
            box-shadow: none !important;
        }

        /* AREA TEKS CARD */
        .st-key-kpi_kmeans button > div,
        .st-key-kpi_clara button > div {
            width: 100% !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: flex-start !important;
            justify-content: center !important;
            text-align: left !important;
        }

        /* JUDUL CARD */
        .st-key-kpi_kmeans button p:first-child,
        .st-key-kpi_clara button p:first-child {
            color: #526071 !important;
            font-size: 12px !important;
            font-weight: 400 !important;
            text-align: left !important;
            margin: 0 0 5px 0 !important;
        }

        /* ANGKA JUMLAH CLUSTER */
        .st-key-kpi_kmeans button p:last-child,
        .st-key-kpi_clara button p:last-child {
            color: #071D35 !important;
            font-size: 29px !important;
            font-weight: 700 !important;
            line-height: 1.2 !important;
            text-align: left !important;
            margin: 0 !important;
        }

        /* HOVER CARD */
        .st-key-kpi_kmeans button:hover,
        .st-key-kpi_clara button:hover {
            border-color: #E8EDF3 !important;
            background: #FFFFFF !important;
            color: inherit !important;
        }

        /* FOCUS CARD */
        .st-key-kpi_kmeans button:focus,
        .st-key-kpi_clara button:focus {
            border-color: #E8EDF3 !important;
            box-shadow: none !important;
        }

        /* CARD UTAMA CLUSTERING - BACKGROUND PUTIH */
        .st-key-card_elbow_method,
        .st-key-card_dist_kmeans,
        .st-key-card_dist_clara,
        .st-key-card_scatter_kmeans,
        .st-key-card_scatter_clara,
        .st-key-card_profile_kmeans,
        .st-key-card_profile_clara,
        .st-key-card_eval_kmeans,
        .st-key-card_eval_clara,
        .st-key-card_manager_comparison,
        .st-key-card_manager_summary,
        .st-key-card_manager_download {
            background-color: #FFFFFF !important;
            border: 1px solid #E8EDF3 !important;
            border-radius: 12px !important;
            padding: 16px !important;
            width: 100%;
            box-sizing: border-box;
        }

        /* Lapisan dalam card */
        .st-key-card_elbow_method > div,
        .st-key-card_dist_kmeans > div,
        .st-key-card_dist_clara > div,
        .st-key-card_scatter_kmeans > div,
        .st-key-card_scatter_clara > div,
        .st-key-card_profile_kmeans > div,
        .st-key-card_profile_clara > div,
        .st-key-card_eval_kmeans > div,
        .st-key-card_eval_clara > div {
            background-color: #FFFFFF !important;
        }

        /* Memastikan seluruh area isi card putih */
        .st-key-card_elbow_method [data-testid="stVerticalBlock"],
        .st-key-card_dist_kmeans [data-testid="stVerticalBlock"],
        .st-key-card_dist_clara [data-testid="stVerticalBlock"],
        .st-key-card_scatter_kmeans [data-testid="stVerticalBlock"],
        .st-key-card_scatter_clara [data-testid="stVerticalBlock"],
        .st-key-card_profile_kmeans [data-testid="stVerticalBlock"],
        .st-key-card_profile_clara [data-testid="stVerticalBlock"],
        .st-key-card_eval_kmeans [data-testid="stVerticalBlock"],
        .st-key-card_eval_clara [data-testid="stVerticalBlock"] {
            background-color: #FFFFFF !important;
        }

        /* Judul card */
        .panel-title {
            color: #092B4B;
            font-size: 15px;
            font-weight: 700;
            margin-bottom: 1px;
        }

        .panel-subtitle {
            color: #657386;
            font-size: 11px;
            margin-bottom: 8px;
        }

        /* Kartu evaluasi */
        .eval-card {
            background: #F0F4F8;
            border-radius: 8px;
            padding: 12px 14px;
            min-height: 88px;
        }

        .eval-label {
            color: #6B7787;
            font-size: 11px;
        }

        .eval-value {
            color: #071D35;
            font-size: 25px;
            font-weight: 700;
            line-height: 1.25;
        }

        .eval-caption {
            color: #687587;
            font-size: 10px;
        }

        /* Tabel profil karakteristik */
        .profile-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 11px;
            color: #172536;
            background-color: #FFFFFF;
        }

        .profile-table th {
            background: #062647;
            color: white;
            padding: 8px 6px;
            text-align: center;
            font-weight: 600;
        }

        .profile-table th:first-child {
            text-align: left;
        }

        .profile-table td {
            padding: 8px 6px;
            border-bottom: 1px solid #E8EDF3;
            text-align: center;
        }

        .profile-table td:first-child {
            text-align: left;
            font-weight: 500;
        }

        .profile-table tr:nth-child(even) {
            background: #F5F8FB;
        }

        /* Badge kategori */
        .tag {
            display: inline-block;
            border-radius: 12px;
            padding: 3px 9px;
            font-size: 10px;
            white-space: nowrap;
        }

        .tag-very-high {
            background: #D1FAE5;
            color: #065F46;
        }

        .tag-high {
            background: #DCE9FF;
            color: #0753B5;
        }

        .tag-medium {
            background: #FFE4C2;
            color: #8A4A00;
        }

        .tag-low {
            background: #E5E9EE;
            color: #344054;
        }

        /* Area grafik Plotly */
        div[data-testid="stPlotlyChart"] {
            background-color: #FFFFFF !important;
            border-radius: 8px !important;
            width: 100%;
        }

        div[data-testid="stPlotlyChart"] > div {
            background-color: #FFFFFF !important;
        }

        hr {
            margin: 0.5rem 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# PEMERIKSAAN HAK AKSES
current_user = st.session_state.get("user", {})
role = current_user.get("role")

if not st.session_state.get("authenticated", False):
    st.error("Silakan login terlebih dahulu.")
    st.stop()

if role not in ("Admin", "Manager", "Staff"):
    st.error("Anda tidak memiliki hak akses ke halaman ini.")
    st.stop()

can_access_manager_features = role in ("Admin", "Manager")

# PARAMETER DAN PENGAMBILAN DATA
RANDOM_STATE = 42
SAMPLE_SIZE = 10
N_SAMPLES = 5
MAX_K = 10

FEATURE_COLUMNS = [
    "Total_Opening",
    "Average_Opening_per_Month",
    "Persentase_Livin",
]

FEATURE_LABELS = {
    "Total_Opening": "Total Pembukaan Rekening",
    "Average_Opening_per_Month": "Rata-rata Pembukaan per Bulan",
    "Persentase_Livin": "Persentase Pembukaan via Livin",
}

@st.cache_data
def load_clustering_data():
    return get_campaign_clustering_data()

try:
    df = load_clustering_data()

except Exception as error:
    st.error(f"Gagal mengambil data clustering: {error}")
    st.stop()

if df.empty:
    st.warning("Data campaign tidak ditemukan.")
    st.stop()

required_columns = [
    "Nama_Campaign",
    *FEATURE_COLUMNS,
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        f"Kolom berikut tidak ditemukan: {missing_columns}"
    )
    st.stop()

df = df[required_columns].copy()

df["Nama_Campaign"] = df["Nama_Campaign"].astype(str)

for column in FEATURE_COLUMNS:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce",
    )

if df[FEATURE_COLUMNS].isnull().any().any():
    st.error(
        "Terdapat nilai kosong pada fitur clustering. "
        "Periksa kembali data hasil pengolahan."
    )
    st.stop()

if len(df) < 3:
    st.error(
        "Jumlah campaign tidak mencukupi untuk proses clustering."
    )
    st.stop()

if df["Nama_Campaign"].duplicated().any():
    st.error(
        "Ditemukan nama campaign duplikat. "
        "Pastikan data clustering berisi satu baris per campaign."
    )
    st.stop()

# NORMALISASI FITUR
X_original = df[FEATURE_COLUMNS].copy()

scaler = MinMaxScaler()

X_scaled = scaler.fit_transform(X_original)

df_scaled = pd.DataFrame(
    X_scaled,
    columns=FEATURE_COLUMNS,
    index=df.index,
)

X = df_scaled.to_numpy(dtype=float)

campaign_names = df["Nama_Campaign"].tolist()

# ELBOW METHOD (PENENTUAN JUMLAH CLUSTER)
k_values = list(
    range(2, min(MAX_K + 1, len(X)))
)

if len(k_values) < 2:
    st.error(
        "Jumlah campaign tidak mencukupi untuk Elbow Method."
    )
    st.stop()

wcss_values = []

for k in k_values:

    model = KMeans(
        n_clusters=k,
        random_state=RANDOM_STATE,
        n_init=20,
        max_iter=300,
    )

    model.fit(X)

    wcss_values.append(model.inertia_)

points = np.column_stack(
    [
        np.array(k_values, dtype=float),
        np.array(wcss_values, dtype=float),
    ]
)

normalized_points = (
    points - points.min(axis=0)
) / (
    points.max(axis=0) - points.min(axis=0) + 1e-12
)

start_point = normalized_points[0]
end_point = normalized_points[-1]

line_vector = end_point - start_point

line_length = np.linalg.norm(line_vector)

if line_length == 0:

    selected_k = k_values[0]

else:

    distances = []

    for point in normalized_points:

        distance = (
            abs(
                np.cross(
                    line_vector,
                    point - start_point,
                )
            )
            / line_length
        )

        distances.append(distance)

    selected_index = int(np.argmax(distances))

    selected_k = k_values[selected_index]

# DATA GRAFIK ELBOW METHOD
elbow_df = pd.DataFrame(
    {
        "Jumlah Cluster (K)": k_values,
        "WCSS": wcss_values,
    }
)

# GRAFIK ELBOW METHOD
fig_elbow = px.line(
    elbow_df,
    x="Jumlah Cluster (K)",
    y="WCSS",
    markers=True,
    labels={
        "Jumlah Cluster (K)": "Jumlah Cluster (K)",
        "WCSS": "Within-Cluster Sum of Squares (WCSS)",
    },
)

fig_elbow.add_vline(
    x=selected_k,
    line_dash="dash",
    line_color="#E59A2F",
    annotation_text=f"K terpilih = {selected_k}",
    annotation_position="top right",
)

fig_elbow.update_traces(
    line=dict(
        color="#0866C6",
        width=3,
    ),
    marker=dict(size=8),
)

fig_elbow.update_layout(
    template="plotly_white",
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    height=380,
    margin=dict(
        l=20,
        r=20,
        t=35,
        b=20,
    ),
)

# FUNGSI EVALUASI CLUSTERING
def evaluate_clustering(X_data, labels):

    unique_labels = np.unique(labels)

    if (
        len(unique_labels) < 2
        or len(unique_labels) >= len(X_data)
    ):
        return np.nan, np.nan

    silhouette = silhouette_score(
        X_data,
        labels,
        metric="euclidean",
    )

    dbi = davies_bouldin_score(
        X_data,
        labels,
    )

    return silhouette, dbi

# IMPLEMENTASI K-MEANS
K_OPTIMAL = selected_k

kmeans_model = KMeans(
    n_clusters=K_OPTIMAL,
    random_state=RANDOM_STATE,
    n_init=20,
    max_iter=300,
)

kmeans_labels = kmeans_model.fit_predict(X)

df_kmeans = df.copy()

df_kmeans["Cluster_KMeans"] = kmeans_labels + 1

kmeans_silhouette, kmeans_dbi = evaluate_clustering(
    X,
    kmeans_labels,
)

# FUNGSI PAM UNTUK CLARA
def clara_pam(
    sample_matrix,
    initial_medoids,
    max_iter=100,
):

    medoids = np.array(
        initial_medoids,
        dtype=int,
    )

    distance_matrix = pairwise_distances(
        sample_matrix,
        metric="euclidean",
    )

    current_cost = np.min(
        distance_matrix[:, medoids],
        axis=1,
    ).sum()

    for _ in range(max_iter):

        best_cost = current_cost

        best_medoids = medoids.copy()

        non_medoids = [
            index
            for index in range(len(sample_matrix))
            if index not in medoids
        ]

        for medoid_position in range(len(medoids)):

            for candidate in non_medoids:

                trial_medoids = medoids.copy()

                trial_medoids[medoid_position] = candidate

                trial_cost = np.min(
                    distance_matrix[:, trial_medoids],
                    axis=1,
                ).sum()

                if trial_cost < best_cost - 1e-12:

                    best_cost = trial_cost

                    best_medoids = trial_medoids.copy()

        if best_cost >= current_cost - 1e-12:
            break

        medoids = best_medoids

        current_cost = best_cost

    return medoids, current_cost

# IMPLEMENTASI CLARA
if SAMPLE_SIZE <= K_OPTIMAL:

    st.error(
        "Ukuran sampel harus lebih besar daripada jumlah cluster."
    )

    st.stop()

if len(X) < SAMPLE_SIZE:

    st.error(
        "Jumlah campaign lebih kecil daripada ukuran sampel CLARA."
    )

    st.stop()

rng = np.random.default_rng(RANDOM_STATE)

full_distance_matrix = pairwise_distances(
    X,
    metric="euclidean",
)

best_total_dissimilarity = np.inf

best_medoids_global = None

best_sample_indices = None

clara_history = []

for sample_number in range(1, N_SAMPLES + 1):

    sample_indices = rng.choice(
        len(X),
        size=SAMPLE_SIZE,
        replace=False,
    )

    sample_matrix = X[sample_indices]

    initial_local_medoids = rng.choice(
        len(sample_indices),
        size=K_OPTIMAL,
        replace=False,
    )

    optimized_local_medoids, sample_cost = clara_pam(
        sample_matrix,
        initial_local_medoids,
    )

    optimized_global_medoids = sample_indices[
        optimized_local_medoids
    ]

    distances_to_medoids = full_distance_matrix[
        :,
        optimized_global_medoids,
    ]

    nearest_distances = np.min(
        distances_to_medoids,
        axis=1,
    )

    total_dissimilarity = float(
        nearest_distances.sum()
    )

    clara_history.append(
        {
            "Sampel": sample_number,
            "Jumlah Campaign Sampel": len(sample_indices),
            "Total Dissimilarity Sampel": sample_cost,
            "Total Dissimilarity Seluruh Data": total_dissimilarity,
        }
    )

    if total_dissimilarity < best_total_dissimilarity:

        best_total_dissimilarity = total_dissimilarity

        best_medoids_global = optimized_global_medoids.copy()

        best_sample_indices = sample_indices.copy()

# HASIL AKHIR CLARA
best_distances = full_distance_matrix[
    :,
    best_medoids_global,
]

clara_labels = np.argmin(
    best_distances,
    axis=1,
)

df_clara = df.copy()

df_clara["Cluster_CLARA"] = clara_labels + 1

df_clara["Jarak_ke_Medoid"] = np.min(
    best_distances,
    axis=1,
)

clara_silhouette, clara_dbi = evaluate_clustering(
    X,
    clara_labels,
)

# FUNGSI TAMPILAN
CLUSTER_COLORS = {
    "Cluster 1": "#4C8DFF",
    "Cluster 2": "#FFB85C",
    "Cluster 3": "#062647",
    "Cluster 4": "#2F7A4A",
}

# GRAFIK DISTRIBUSI CAMPAIGN
def make_distribution_chart(data, cluster_column):

    counts = (
        data.groupby(cluster_column)
        .size()
        .reindex(
            range(1, K_OPTIMAL + 1),
            fill_value=0,
        )
        .reset_index(name="Jumlah Campaign")
    )

    counts["Nama Cluster"] = (
        "Cluster " + counts[cluster_column].astype(str)
    )

    color_map = {
        f"Cluster {i}": list(CLUSTER_COLORS.values())[i - 1]
        for i in range(1, K_OPTIMAL + 1)
    }

    fig = px.bar(
        counts,
        x="Nama Cluster",
        y="Jumlah Campaign",
        text="Jumlah Campaign",
        color="Nama Cluster",
        color_discrete_map=color_map,
        category_orders={
            "Nama Cluster": [
                f"Cluster {i}"
                for i in range(1, K_OPTIMAL + 1)
            ]
        },
    )

    fig.update_traces(
        textposition="outside",
        marker_line_width=0,
        width=0.65,
    )

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=205,
        showlegend=False,
        margin=dict(
            l=5,
            r=5,
            t=12,
            b=5,
        ),
        xaxis_title=None,
        yaxis_title=None,
        yaxis=dict(
            rangemode="tozero",
            gridcolor="#E8EDF3",
            zeroline=False,
        ),
        xaxis=dict(
            showgrid=False,
            tickfont=dict(
                size=10,
                color="#3F4B59",
            ),
        ),
        font=dict(
            family="Arial",
            size=10,
            color="#27384A",
        ),
    )

    return fig

# SCATTER PLOT CAMPAIGN
def make_scatter_chart(data, cluster_column):

    chart_data = data.copy()

    chart_data["Cluster"] = (
        "Cluster " + chart_data[cluster_column].astype(str)
    )

    fig = px.scatter(
        chart_data,
        x="Total_Opening",
        y="Average_Opening_per_Month",
        color="Cluster",
        hover_name="Nama_Campaign",
        color_discrete_map=CLUSTER_COLORS,
        category_orders={
            "Cluster": [
                f"Cluster {i}"
                for i in range(1, K_OPTIMAL + 1)
            ]
        },
        labels={
            "Total_Opening": "Total Pembukaan Rekening ",
            "Average_Opening_per_Month": "Rata-rata Pembukaan per Bulan ",
            "Cluster": "Cluster ",
        },
    )

    fig.update_traces(
        marker=dict(
            size=7,
            opacity=0.95,
        )
    )

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=205,
        margin=dict(
            l=8,
            r=8,
            t=8,
            b=8,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=9),
            title=None,
        ),
        xaxis=dict(
            title=None,
            gridcolor="#E8EDF3",
            zeroline=False,
            tickfont=dict(size=8),
        ),
        yaxis=dict(
            title=None,
            gridcolor="#E8EDF3",
            zeroline=False,
            tickfont=dict(size=8),
        ),
        font=dict(
            family="Arial",
            size=9,
            color="#27384A",
        ),
    )

    return fig

# PENENTUAN KATEGORI KARAKTERISTIK
def levels_for_four_clusters(ordered_values):

    categories = [
        "Rendah",
        "Sedang",
        "Tinggi",
        "Sangat Tinggi"
    ]

    result = [None] * len(ordered_values)

    valid_values = [
        (index, float(value))
        for index, value in enumerate(ordered_values)
        if pd.notna(value)
    ]

    sorted_values = sorted(
        valid_values,
        key=lambda item: item[1]
    )

    previous_value = None
    current_category = None

    for index, value in sorted_values:

        if previous_value is None or value != previous_value:

            rank = sorted_values.index((index, value))

            current_category = categories[rank]

            previous_value = value

        result[index] = current_category

    return result

# TABEL PROFIL KARAKTERISTIK CLUSTER
def make_profile_html(data, cluster_column):

    profile = (
        data.groupby(cluster_column)
        .agg(
            total=("Total_Opening", "mean"),
            monthly=("Average_Opening_per_Month", "mean"),
            livin=("Persentase_Livin", "mean"),
        )
        .reindex(range(1, K_OPTIMAL + 1))
    )

    profile["web"] = 100 - profile["livin"]

    rows = [
        ("Total Pembukaan", "total"),
        ("Rata-rata per Bulan", "monthly"),
        ("Persentase Livin", "livin"),
        ("Persentase Web", "web"),
    ]

    html = [
        '<table class="profile-table"><thead><tr>',
        '<th>Karakteristik</th>',
    ]

    for cluster_number in range(1, K_OPTIMAL + 1):

        html.append(
            f"<th>Cluster {cluster_number}</th>"
        )

    html.append("</tr></thead><tbody>")

    for label, column in rows:

        html.append(
            f"<tr><td>{label}</td>"
        )

        values = profile[column].tolist()

        levels = levels_for_four_clusters(values)

        for level in levels:

            css_class = {
                "Rendah": "tag-low",
                "Sedang": "tag-medium",
                "Tinggi": "tag-high",
                "Sangat Tinggi": "tag-very-high"
            }[level]

            html.append(
                f'<td><span class="tag {css_class}">{level}</span></td>'
            )

        html.append("</tr>")

    html.append("</tbody></table>")

    return "".join(html)

# KOMPONEN JUDUL PANEL
def panel_heading(title, subtitle):

    st.markdown(
        f'<div class="panel-title">{title}</div>'
        f'<div class="panel-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )

# KOMPONEN KARTU EVALUASI
def evaluation_card(label, value, caption):

    st.markdown(
        f"""
        <div class="eval-card">
            <div class="eval-label">{label}</div>
            <div class="eval-value">{value}</div>
            <div class="eval-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# RINGKASAN UTAMA
metric1, metric2, metric3 = st.columns(3, gap="medium")

with metric1:

    st.metric(
        "Jumlah Campaign",
        f"{len(df):,}",
    )

with metric2:

    with st.container(key="kpi_kmeans"):

        if st.button(
            f"Jumlah Cluster K-Means\n\n{K_OPTIMAL}",
            key="button_kmeans_elbow",
            use_container_width=True,
        ):

            if st.session_state.get("show_elbow_method") == "K-Means":

                st.session_state["show_elbow_method"] = None

            else:

                st.session_state["show_elbow_method"] = "K-Means"

with metric3:

    with st.container(key="kpi_clara"):

        if st.button(
            f"Jumlah Cluster CLARA\n\n{K_OPTIMAL}",
            key="button_clara_elbow",
            use_container_width=True,
        ):

            if st.session_state.get("show_elbow_method") == "CLARA":

                st.session_state["show_elbow_method"] = None

            else:

                st.session_state["show_elbow_method"] = "CLARA"

# VISUALISASI ELBOW METHOD
selected_method = st.session_state.get("show_elbow_method")

if selected_method:

    st.markdown(
        "<div style='height: 8px'></div>",
        unsafe_allow_html=True,
    )

    with st.container(
        border=True,
        key="card_elbow_method",
    ):

        panel_heading(
            "Penentuan Jumlah Cluster - Elbow Method",
            f"Dasar penentuan jumlah cluster untuk metode {selected_method}",
        )

        st.plotly_chart(
            fig_elbow,
            use_container_width=True,
            config={
                "displayModeBar": False,
            },
        )

        st.success(
            f"Berdasarkan hasil Elbow Method, "
            f"jumlah cluster yang digunakan adalah "
            f"K = {K_OPTIMAL}."
        )

        st.caption(
            "Elbow Method dihitung menggunakan K-Means. "
            "Jumlah cluster hasil penentuan tersebut kemudian "
            "digunakan secara konsisten pada implementasi K-Means "
            "dan CLARA."
        )

st.markdown(
    "<div style='height: 8px'></div>",
    unsafe_allow_html=True,
)

# DISTRIBUSI CAMPAIGN PER CLUSTER
dist_left, dist_right = st.columns(
    2,
    gap="medium",
)

with dist_left:

    with st.container(
        border=True,
        key="card_dist_kmeans",
    ):

        panel_heading(
            "Distribusi Campaign per Cluster (K-Means)",
            "Sebaran frekuensi campaign hasil partisi K-Means",
        )

        st.plotly_chart(
            make_distribution_chart(
                df_kmeans,
                "Cluster_KMeans",
            ),
            use_container_width=True,
            config={
                "displayModeBar": False,
            },
        )

with dist_right:

    with st.container(
        border=True,
        key="card_dist_clara",
    ):

        panel_heading(
            "Distribusi Campaign per Cluster (CLARA)",
            "Sebaran frekuensi campaign hasil sampling medoid CLARA",
        )

        st.plotly_chart(
            make_distribution_chart(
                df_clara,
                "Cluster_CLARA",
            ),
            use_container_width=True,
            config={
                "displayModeBar": False,
            },
        )

# VISUALISASI CAMPAIGN
scatter_left, scatter_right = st.columns(
    2,
    gap="medium",
)

with scatter_left:

    with st.container(
        border=True,
        key="card_scatter_kmeans",
    ):

        panel_heading(
            "Visualisasi Campaign (K-Means)",
            "Sumbu X: Total Pembukaan | Sumbu Y: Rata-rata per Bulan",
        )

        st.plotly_chart(
            make_scatter_chart(
                df_kmeans,
                "Cluster_KMeans",
            ),
            use_container_width=True,
            config={
                "displayModeBar": False,
            },
        )

with scatter_right:

    with st.container(
        border=True,
        key="card_scatter_clara",
    ):

        panel_heading(
            "Visualisasi Campaign (CLARA)",
            "Sumbu X: Total Pembukaan | Sumbu Y: Rata-rata per Bulan",
        )

        st.plotly_chart(
            make_scatter_chart(
                df_clara,
                "Cluster_CLARA",
            ),
            use_container_width=True,
            config={
                "displayModeBar": False,
            },
        )

# PROFIL KARAKTERISTIK CLUSTER
profile_left, profile_right = st.columns(
    2,
    gap="medium",
)

with profile_left:

    with st.container(
        border=True,
        key="card_profile_kmeans",
    ):

        panel_heading(
            "Profil Karakteristik Cluster (K-Means)",
            "Interpretasi centroid terhadap metrik pembukaan rekening",
        )

        st.markdown(
            make_profile_html(
                df_kmeans,
                "Cluster_KMeans",
            ),
            unsafe_allow_html=True,
        )

with profile_right:

    with st.container(
        border=True,
        key="card_profile_clara",
    ):

        panel_heading(
            "Profil Karakteristik Cluster (CLARA)",
            "Interpretasi medoid terhadap metrik pembukaan rekening",
        )

        st.markdown(
            make_profile_html(
                df_clara,
                "Cluster_CLARA",
            ),
            unsafe_allow_html=True,
        )

# EVALUASI K-MEANS DAN CLARA
eval_left, eval_right = st.columns(
    2,
    gap="medium",
)

with eval_left:

    with st.container(
        border=True,
        key="card_eval_kmeans",
    ):

        panel_heading(
            "Evaluasi K-Means",
            f"k = {K_OPTIMAL}",
        )

        score1, score2 = st.columns(
            2,
            gap="small",
        )

        st.markdown(
            "<div style='height: 16px;'></div>",
            unsafe_allow_html=True,
        )

        with score1:

            evaluation_card(
                "Silhouette Score",
                f"{kmeans_silhouette:.2f}".replace(".", ","),
                "Tingkat separasi cluster",
            )

        with score2:

            evaluation_card(
                "Davies-Bouldin Index (DBI)",
                f"{kmeans_dbi:.2f}".replace(".", ","),
                "Tingkat dispersi cluster",
            )

with eval_right:

    with st.container(
        border=True,
        key="card_eval_clara",
    ):

        panel_heading(
            "Evaluasi CLARA",
            f"k = {K_OPTIMAL}",
        )

        score1, score2 = st.columns(
            2,
            gap="small",
        )

        st.markdown(
            "<div style='height: 16px;'></div>",
            unsafe_allow_html=True,
        )

        with score1:

            evaluation_card(
                "Silhouette Score",
                f"{clara_silhouette:.2f}".replace(".", ","),
                "Tingkat separasi cluster",
            )

        with score2:

            evaluation_card(
                "Davies-Bouldin Index (DBI)",
                f"{clara_dbi:.2f}".replace(".", ","),
                "Tingkat dispersi cluster",
            )

# FITUR TAMBAHAN ADMIN DAN MANAGER
if can_access_manager_features:

    st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)

    st.markdown(
        "<h3 style='color:#08294A;'>Analisis dan Perbandingan Clustering</h3>",
        unsafe_allow_html=True,
    )

    st.caption(
        "Bagian ini menyediakan perbandingan hasil clustering, "
        "ringkasan karakteristik campaign, dan unduhan laporan."
    )

    # 1. PERBANDINGAN K-MEANS DAN CLARA
    with st.container(border=True, key="card_manager_comparison"):

        panel_heading(
            "Perbandingan Hasil K-Means dan CLARA",
            "Perbandingan jumlah campaign pada setiap cluster",
        )

        comparison_data = []

        for cluster_number in range(1, K_OPTIMAL + 1):

            total_kmeans = int(
                (df_kmeans["Cluster_KMeans"] == cluster_number).sum()
            )

            total_clara = int(
                (df_clara["Cluster_CLARA"] == cluster_number).sum()
            )

            comparison_data.append({
                "Cluster": f"Cluster {cluster_number}",
                "K-Means": total_kmeans,
                "CLARA": total_clara,
                "Selisih": total_kmeans - total_clara,
            })

        comparison_df = pd.DataFrame(comparison_data)

        st.table(
            comparison_df,
            hide_index=True,
        )

        st.caption(
            "Selisih dihitung dari jumlah campaign K-Means dikurangi "
            "jumlah campaign CLARA pada nomor cluster yang sama."
        )

    # 2. RINGKASAN ANALISIS CAMPAIGN
    with st.container(border=True, key="card_manager_summary"):

        panel_heading(
            "Ringkasan Analisis Campaign",
            "Ringkasan berdasarkan distribusi dan karakteristik hasil clustering",
        )

        summary_columns = st.columns(2, gap="small")

        for index, (method_name, data, cluster_column) in enumerate([
            ("K-Means", df_kmeans, "Cluster_KMeans"),
            ("CLARA", df_clara, "Cluster_CLARA"),
        ]):

            with summary_columns[index]:

                st.markdown(f"**Hasil {method_name}**")

                cluster_counts = (
                    data[cluster_column]
                    .value_counts()
                    .reindex(
                        range(1, K_OPTIMAL + 1),
                        fill_value=0,
                    )
                )

                largest_cluster = int(cluster_counts.idxmax())
                largest_count = int(cluster_counts.max())

                st.write(
                    f"Jumlah campaign terbanyak berada pada "
                    f"Cluster {largest_cluster}, yaitu "
                    f"{largest_count} campaign."
                )

                profile_summary = (
                    data.groupby(cluster_column)
                    .agg(
                        total_opening=("Total_Opening", "mean"),
                        monthly_opening=(
                            "Average_Opening_per_Month",
                            "mean",
                        ),
                        livin_percentage=("Persentase_Livin", "mean"),
                    )
                    .reindex(range(1, K_OPTIMAL + 1))
                )

                profile_summary["web_percentage"] = (
                    100 - profile_summary["livin_percentage"]
                )

                profile_summary.index = [
                    f"Cluster {cluster_number}"
                    for cluster_number in profile_summary.index
                ]

                st.table(
                    profile_summary.rename(columns={
                        "total_opening": "Rata-rata Total Pembukaan",
                        "monthly_opening": "Rata-rata Pembukaan per Bulan",
                        "livin_percentage": "Persentase Livin",
                        "web_percentage": "Persentase Web",
                    }).round(2),
                )

    # 3. DOWNLOAD LAPORAN CLUSTERING
    with st.container(border=True, key="card_manager_download"):

        panel_heading(
            "Download Laporan Clustering",
            "Unduh hasil pengelompokan campaign dalam format Excel",
        )

        report_buffer = io.BytesIO()

        report_assignments = df[
            [
                "Nama_Campaign",
                *FEATURE_COLUMNS,
            ]
        ].copy()

        report_assignments["Cluster_KMeans"] = (
            df_kmeans["Cluster_KMeans"].values
        )

        report_assignments["Cluster_CLARA"] = (
            df_clara["Cluster_CLARA"].values
        )

        report_assignments["Jarak_ke_Medoid_CLARA"] = (
            df_clara["Jarak_ke_Medoid"].values
        )

        profile_kmeans = (
            df_kmeans.groupby("Cluster_KMeans")
            .agg(
                Jumlah_Campaign=("Nama_Campaign", "count"),
                Rata_rata_Total_Pembukaan=("Total_Opening", "mean"),
                Rata_rata_Pembukaan_Bulanan=(
                    "Average_Opening_per_Month",
                    "mean",
                ),
                Persentase_Livin=("Persentase_Livin", "mean"),
            )
            .reset_index()
        )

        profile_kmeans["Persentase_Web"] = (
            100 - profile_kmeans["Persentase_Livin"]
        )

        profile_clara = (
            df_clara.groupby("Cluster_CLARA")
            .agg(
                Jumlah_Campaign=("Nama_Campaign", "count"),
                Rata_rata_Total_Pembukaan=("Total_Opening", "mean"),
                Rata_rata_Pembukaan_Bulanan=(
                    "Average_Opening_per_Month",
                    "mean",
                ),
                Persentase_Livin=("Persentase_Livin", "mean"),
            )
            .reset_index()
        )

        profile_clara["Persentase_Web"] = (
            100 - profile_clara["Persentase_Livin"]
        )

        evaluation_report = pd.DataFrame([
            {
                "Metode": "K-Means",
                "Jumlah_Cluster": K_OPTIMAL,
                "Silhouette_Score": kmeans_silhouette,
                "Davies_Bouldin_Index": kmeans_dbi,
            },
            {
                "Metode": "CLARA",
                "Jumlah_Cluster": K_OPTIMAL,
                "Silhouette_Score": clara_silhouette,
                "Davies_Bouldin_Index": clara_dbi,
            },
        ])

        comparison_report = comparison_df.copy()

        clara_history_report = pd.DataFrame(clara_history)

        with pd.ExcelWriter(
            report_buffer,
            engine="openpyxl",
        ) as writer:

            report_assignments.to_excel(
                writer,
                sheet_name="Hasil Clustering",
                index=False,
            )

            comparison_report.to_excel(
                writer,
                sheet_name="Perbandingan",
                index=False,
            )

            profile_kmeans.to_excel(
                writer,
                sheet_name="Profil K-Means",
                index=False,
            )

            profile_clara.to_excel(
                writer,
                sheet_name="Profil CLARA",
                index=False,
            )

            evaluation_report.to_excel(
                writer,
                sheet_name="Evaluasi",
                index=False,
            )

            clara_history_report.to_excel(
                writer,
                sheet_name="Riwayat CLARA",
                index=False,
            )

        report_buffer.seek(0)

        st.download_button(
            label="Download Laporan Clustering",
            data=report_buffer.getvalue(),
            file_name="Laporan_Clustering_Tabungan_NOW.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            use_container_width=True,
            key="download_clustering_report",
        )

