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


# ============================================================
# KONFIGURASI HALAMAN DAN STYLE
# ============================================================
st.markdown(
    """
    <style>
        .stApp { background: #F4F7FB; }
        h1, h2, h3, h4, label { color: #08294A; }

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

        .st-key-kpi_kmeans button,
        .st-key-kpi_clara button,
        .st-key-kpi_kmedoids button {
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
        .st-key-kpi_kmeans button > div,
        .st-key-kpi_clara button > div,
        .st-key-kpi_kmedoids button > div {
            width: 100% !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: flex-start !important;
            justify-content: center !important;
            text-align: left !important;
        }
        .st-key-kpi_kmeans button p:first-child,
        .st-key-kpi_clara button p:first-child,
        .st-key-kpi_kmedoids button p:first-child {
            color: #526071 !important;
            font-size: 12px !important;
            font-weight: 400 !important;
            text-align: left !important;
            margin: 0 0 5px 0 !important;
        }
        .st-key-kpi_kmeans button p:last-child,
        .st-key-kpi_clara button p:last-child,
        .st-key-kpi_kmedoids button p:last-child {
            color: #071D35 !important;
            font-size: 29px !important;
            font-weight: 700 !important;
            line-height: 1.2 !important;
            text-align: left !important;
            margin: 0 !important;
        }
        .st-key-kpi_kmeans button:hover,
        .st-key-kpi_clara button:hover,
        .st-key-kpi_kmedoids button:hover,
        .st-key-kpi_kmeans button:focus,
        .st-key-kpi_clara button:focus,
        .st-key-kpi_kmedoids button:focus {
            border-color: #E8EDF3 !important;
            background: #FFFFFF !important;
            box-shadow: none !important;
            color: inherit !important;
        }

        .st-key-card_elbow_method,
        .st-key-card_dist_kmeans,
        .st-key-card_dist_clara,
        .st-key-card_dist_kmedoids,
        .st-key-card_scatter_kmeans,
        .st-key-card_scatter_clara,
        .st-key-card_scatter_kmedoids,
        .st-key-card_profile_kmeans,
        .st-key-card_profile_clara,
        .st-key-card_profile_kmedoids,
        .st-key-card_eval_kmeans,
        .st-key-card_eval_clara,
        .st-key-card_eval_kmedoids,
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

        .st-key-card_elbow_method > div,
        .st-key-card_dist_kmeans > div,
        .st-key-card_dist_clara > div,
        .st-key-card_dist_kmedoids > div,
        .st-key-card_scatter_kmeans > div,
        .st-key-card_scatter_clara > div,
        .st-key-card_scatter_kmedoids > div,
        .st-key-card_profile_kmeans > div,
        .st-key-card_profile_clara > div,
        .st-key-card_profile_kmedoids > div,
        .st-key-card_eval_kmeans > div,
        .st-key-card_eval_clara > div,
        .st-key-card_eval_kmedoids > div,
        .st-key-card_elbow_method [data-testid="stVerticalBlock"],
        .st-key-card_dist_kmeans [data-testid="stVerticalBlock"],
        .st-key-card_dist_clara [data-testid="stVerticalBlock"],
        .st-key-card_dist_kmedoids [data-testid="stVerticalBlock"],
        .st-key-card_scatter_kmeans [data-testid="stVerticalBlock"],
        .st-key-card_scatter_clara [data-testid="stVerticalBlock"],
        .st-key-card_scatter_kmedoids [data-testid="stVerticalBlock"],
        .st-key-card_profile_kmeans [data-testid="stVerticalBlock"],
        .st-key-card_profile_clara [data-testid="stVerticalBlock"],
        .st-key-card_profile_kmedoids [data-testid="stVerticalBlock"],
        .st-key-card_eval_kmeans [data-testid="stVerticalBlock"],
        .st-key-card_eval_clara [data-testid="stVerticalBlock"],
        .st-key-card_eval_kmedoids [data-testid="stVerticalBlock"] {
            background-color: #FFFFFF !important;
        }

        .st-key-card_eval_kmeans,
        .st-key-card_eval_clara,
        .st-key-card_eval_kmedoids {
            padding-bottom: 24px !important;
        }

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
        .eval-card {
            background: #F0F4F8 !important;
            border: 1px solid #E3EAF2;
            border-radius: 8px;
            padding: 12px 14px;
            min-height: 88px;
            margin-top: 10px;
            margin-bottom: 12px;
            box-sizing: border-box;
            width: 100%;
        }
        .eval-label { color: #6B7787; font-size: 11px; }
        .eval-value {
            color: #071D35;
            font-size: 25px;
            font-weight: 700;
            line-height: 1.25;
        }
        .eval-caption { color: #687587; font-size: 10px; }

        .profile-table {
            width: 100%;
            max-width: 100%;
            table-layout: fixed;
            border-collapse: collapse;
            font-size: 9px;
            color: #172536;
            background-color: #FFFFFF;
        }
        .profile-table th {
            background: #062647;
            color: white;
            padding: 7px 2px;
            text-align: center;
            font-weight: 600;
            overflow-wrap: anywhere;
        }
        .profile-table th:first-child { text-align: left; width: 31%; }
        .profile-table td {
            padding: 7px 2px;
            border-bottom: 1px solid #E8EDF3;
            text-align: center;
            overflow-wrap: anywhere;
        }
        .profile-table td:first-child {
            text-align: left;
            font-weight: 500;
            width: 31%;
        }
        .profile-table .tag {
            max-width: 100%;
            white-space: normal;
            overflow-wrap: anywhere;
            padding: 3px 4px;
            line-height: 1.25;
            text-align: center;
        }
        .profile-table tr:nth-child(even) { background: #F5F8FB; }

        .tag {
            display: inline-block;
            border-radius: 12px;
            padding: 3px 9px;
            font-size: 10px;
            white-space: nowrap;
        }
        .tag-very-high { background: #D1FAE5; color: #065F46; }
        .tag-high { background: #DCE9FF; color: #0753B5; }
        .tag-medium { background: #FFE4C2; color: #8A4A00; }
        .tag-low { background: #E5E9EE; color: #344054; }

        div[data-testid="stPlotlyChart"] {
            background-color: #FFFFFF !important;
            border-radius: 8px !important;
            width: 100%;
        }
        div[data-testid="stPlotlyChart"] > div {
            background-color: #FFFFFF !important;
        }
        hr { margin: 0.5rem 0; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# PEMERIKSAAN HAK AKSES
# ============================================================
current_user = st.session_state.get("user", {})
role = current_user.get("role")

if not st.session_state.get("authenticated", False):
    st.error("Silakan login terlebih dahulu.")
    st.stop()

if role not in ("Admin", "Manager", "Staff"):
    st.error("Anda tidak memiliki hak akses ke halaman ini.")
    st.stop()

can_access_manager_features = role in ("Admin", "Manager")


# ============================================================
# PARAMETER DAN PENGAMBILAN DATA
# ============================================================
RANDOM_STATE = 42
SAMPLE_SIZE = 10
N_SAMPLES = 5
MAX_K = 10
N_INIT_KMEDOIDS = 10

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

required_columns = ["Nama_Campaign", *FEATURE_COLUMNS]
missing_columns = [
    column for column in required_columns if column not in df.columns
]

if missing_columns:
    st.error(f"Kolom berikut tidak ditemukan: {missing_columns}")
    st.stop()

df = df[required_columns].copy()
df["Nama_Campaign"] = df["Nama_Campaign"].astype(str)

for column in FEATURE_COLUMNS:
    df[column] = pd.to_numeric(df[column], errors="coerce")

if df[FEATURE_COLUMNS].isnull().any().any():
    st.error(
        "Terdapat nilai kosong pada fitur clustering. "
        "Periksa kembali data hasil pengolahan."
    )
    st.stop()

if len(df) < 3:
    st.error("Jumlah campaign tidak mencukupi untuk proses clustering.")
    st.stop()

if df["Nama_Campaign"].duplicated().any():
    st.error(
        "Ditemukan nama campaign duplikat. "
        "Pastikan data clustering berisi satu baris per campaign."
    )
    st.stop()


# ============================================================
# NORMALISASI FITUR
# ============================================================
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


# ============================================================
# ELBOW METHOD
# ============================================================
k_values = list(range(2, min(MAX_K + 1, len(X))))

if len(k_values) < 2:
    st.error("Jumlah campaign tidak mencukupi untuk Elbow Method.")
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
    [np.array(k_values, dtype=float), np.array(wcss_values, dtype=float)]
)
normalized_points = (
    (points - points.min(axis=0))
    / (points.max(axis=0) - points.min(axis=0) + 1e-12)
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
            abs(np.cross(line_vector, point - start_point)) / line_length
        )
        distances.append(distance)
    selected_index = int(np.argmax(distances))
    selected_k = k_values[selected_index]

K_OPTIMAL = selected_k

elbow_df = pd.DataFrame(
    {"Jumlah Cluster (K)": k_values, "WCSS": wcss_values}
)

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
    x=K_OPTIMAL,
    line_dash="dash",
    line_color="#E59A2F",
    annotation_text=f"K terpilih = {K_OPTIMAL}",
    annotation_position="top right",
)
fig_elbow.update_traces(
    line=dict(color="#0866C6", width=3),
    marker=dict(size=8),
)
fig_elbow.update_layout(
    template="plotly_white",
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    height=380,
    margin=dict(l=20, r=20, t=35, b=20),
)


# ============================================================
# FUNGSI EVALUASI DAN ALGORITMA PAM
# ============================================================
def evaluate_clustering(X_data, labels):
    unique_labels = np.unique(labels)
    if len(unique_labels) < 2 or len(unique_labels) >= len(X_data):
        return np.nan, np.nan

    silhouette = silhouette_score(
        X_data,
        labels,
        metric="euclidean",
    )
    dbi = davies_bouldin_score(X_data, labels)
    return silhouette, dbi


def pam_optimize_medoids(
    distance_matrix,
    initial_medoids,
    max_iter=100,
):
    """
    Tahap optimasi medoid dengan pendekatan swap pada algoritma PAM.
    distance_matrix adalah matriks jarak seluruh objek dalam data yang
    sedang diproses (seluruh data untuk K-Medoids, sampel untuk CLARA).
    """
    medoids = np.array(initial_medoids, dtype=int)
    n_objects = distance_matrix.shape[0]

    current_cost = float(
        np.min(distance_matrix[:, medoids], axis=1).sum()
    )

    for _ in range(max_iter):
        best_cost = current_cost
        best_medoids = medoids.copy()
        medoid_set = set(medoids.tolist())
        non_medoids = [
            index for index in range(n_objects)
            if index not in medoid_set
        ]

        for medoid_position in range(len(medoids)):
            for candidate in non_medoids:
                trial_medoids = medoids.copy()
                trial_medoids[medoid_position] = candidate
                trial_cost = float(
                    np.min(distance_matrix[:, trial_medoids], axis=1).sum()
                )

                if trial_cost < best_cost - 1e-12:
                    best_cost = trial_cost
                    best_medoids = trial_medoids.copy()

        if best_cost >= current_cost - 1e-12:
            break

        medoids = best_medoids
        current_cost = best_cost

    return medoids, current_cost


# ============================================================
# IMPLEMENTASI K-MEANS
# ============================================================
kmeans_model = KMeans(
    n_clusters=K_OPTIMAL,
    random_state=RANDOM_STATE,
    n_init=20,
    max_iter=300,
)
kmeans_labels = kmeans_model.fit_predict(X)

df_kmeans = df.copy()
df_kmeans["Cluster_KMeans"] = kmeans_labels + 1

kmeans_silhouette, kmeans_dbi = evaluate_clustering(X, kmeans_labels)


# ============================================================
# IMPLEMENTASI K-MEDOIDS (PAM PADA SELURUH DATA)
# ============================================================
full_distance_matrix = pairwise_distances(X, metric="euclidean")
rng_kmedoids = np.random.default_rng(RANDOM_STATE)

best_kmedoids_cost = np.inf
best_kmedoids_indices = None

for _ in range(N_INIT_KMEDOIDS):
    initial_medoids = rng_kmedoids.choice(
        len(X),
        size=K_OPTIMAL,
        replace=False,
    )
    candidate_medoids, candidate_cost = pam_optimize_medoids(
        full_distance_matrix,
        initial_medoids,
    )

    if candidate_cost < best_kmedoids_cost:
        best_kmedoids_cost = candidate_cost
        best_kmedoids_indices = candidate_medoids.copy()

kmedoids_distance_matrix = full_distance_matrix[:, best_kmedoids_indices]
kmedoids_labels = np.argmin(kmedoids_distance_matrix, axis=1)
kmedoids_nearest_distances = np.min(kmedoids_distance_matrix, axis=1)

df_kmedoids = df.copy()
df_kmedoids["Cluster_KMedoids"] = kmedoids_labels + 1
df_kmedoids["Jarak_ke_Medoid_KMedoids"] = kmedoids_nearest_distances

kmedoids_silhouette, kmedoids_dbi = evaluate_clustering(
    X,
    kmedoids_labels,
)

kmedoids_campaigns = [
    campaign_names[index] for index in best_kmedoids_indices
]


# ============================================================
# IMPLEMENTASI CLARA
# ============================================================
if SAMPLE_SIZE <= K_OPTIMAL:
    st.error("Ukuran sampel harus lebih besar daripada jumlah cluster.")
    st.stop()

if len(X) < SAMPLE_SIZE:
    st.error("Jumlah campaign lebih kecil daripada ukuran sampel CLARA.")
    st.stop()

rng_clara = np.random.default_rng(RANDOM_STATE)
best_total_dissimilarity = np.inf
best_medoids_global = None
best_sample_indices = None
clara_history = []

for sample_number in range(1, N_SAMPLES + 1):
    sample_indices = rng_clara.choice(
        len(X),
        size=SAMPLE_SIZE,
        replace=False,
    )
    sample_matrix = X[sample_indices]
    sample_distance_matrix = pairwise_distances(
        sample_matrix,
        metric="euclidean",
    )

    initial_local_medoids = rng_clara.choice(
        len(sample_indices),
        size=K_OPTIMAL,
        replace=False,
    )

    optimized_local_medoids, sample_cost = pam_optimize_medoids(
        sample_distance_matrix,
        initial_local_medoids,
    )

    optimized_global_medoids = sample_indices[optimized_local_medoids]
    distances_to_medoids = full_distance_matrix[:, optimized_global_medoids]
    nearest_distances = np.min(distances_to_medoids, axis=1)
    total_dissimilarity = float(nearest_distances.sum())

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

best_distances = full_distance_matrix[:, best_medoids_global]
clara_labels = np.argmin(best_distances, axis=1)
clara_nearest_distances = np.min(best_distances, axis=1)

df_clara = df.copy()
df_clara["Cluster_CLARA"] = clara_labels + 1
df_clara["Jarak_ke_Medoid_CLARA"] = clara_nearest_distances

clara_silhouette, clara_dbi = evaluate_clustering(X, clara_labels)

clara_medoids_campaigns = [
    campaign_names[index] for index in best_medoids_global
]


# ============================================================
# FUNGSI TAMPILAN
# ============================================================
CLUSTER_COLOR_LIST = [
    "#4C8DFF",
    "#FFB85C",
    "#062647",
    "#2F7A4A",
    "#8B5CF6",
    "#D65A72",
    "#2A9D8F",
    "#9A7B4F",
    "#64748B",
    "#C084FC",
]
CLUSTER_COLORS = {
    f"Cluster {i + 1}": color
    for i, color in enumerate(CLUSTER_COLOR_LIST)
}


def make_distribution_chart(data, cluster_column):
    counts = (
        data.groupby(cluster_column)
        .size()
        .reindex(range(1, K_OPTIMAL + 1), fill_value=0)
        .reset_index(name="Jumlah Campaign")
    )
    counts["Nama Cluster"] = "Cluster " + counts[cluster_column].astype(str)

    fig = px.bar(
        counts,
        x="Nama Cluster",
        y="Jumlah Campaign",
        text="Jumlah Campaign",
        color="Nama Cluster",
        color_discrete_map=CLUSTER_COLORS,
        category_orders={
            "Nama Cluster": [
                f"Cluster {i}" for i in range(1, K_OPTIMAL + 1)
            ]
        },
    )
    fig.update_traces(
        textposition="outside",
        marker_line_width=0,
        cliponaxis=False,
    )
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=205,
        showlegend=False,
        margin=dict(l=8, r=8, t=8, b=5),
        xaxis_title=None,
        yaxis_title=None,
        xaxis=dict(
            showgrid=False,
            tickfont=dict(size=9, color="#3F4B59"),
        ),
        yaxis=dict(
            rangemode="tozero",
            gridcolor="#E8EDF3",
            zeroline=False,
            tickfont=dict(size=9, color="#3F4B59"),
        ),
        font=dict(family="Arial", size=9, color="#27384A"),
    )
    return fig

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
                f"Cluster {i}" for i in range(1, K_OPTIMAL + 1)
            ]
        },
        labels={
            "Total_Opening": "Total Pembukaan Rekening",
            "Average_Opening_per_Month": "Rata-rata Pembukaan per Bulan",
            "Cluster": "Cluster",
        },
    )
    fig.update_traces(marker=dict(size=7, opacity=0.95))
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=235,
        margin=dict(l=8, r=8, t=42, b=8),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.12,
            xanchor="center",
            x=0.5,
            font=dict(size=8),
            title=None,
            entrywidth=62,
            entrywidthmode="pixels",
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
        font=dict(family="Arial", size=9, color="#27384A"),
    )
    return fig


def levels_for_clusters(values):
    """
    Label kategori untuk interpretasi profil.
    Nilai dirangking di antara cluster pada indikator yang sama,
    kemudian dipetakan ke empat tingkat deskriptif.
    """
    categories = ["Rendah", "Sedang", "Tinggi", "Sangat Tinggi"]
    valid = pd.Series(values, dtype="float64")
    result = []

    valid_values = valid.dropna()
    if valid_values.empty:
        return ["Tidak tersedia"] * len(values)

    ranks = valid_values.rank(method="average", pct=True)

    for value in valid:
        if pd.isna(value):
            result.append("Tidak tersedia")
        else:
            percentile = float(ranks.loc[valid[valid == value].index[0]])
            if percentile <= 0.25:
                result.append(categories[0])
            elif percentile <= 0.50:
                result.append(categories[1])
            elif percentile <= 0.75:
                result.append(categories[2])
            else:
                result.append(categories[3])
    return result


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
        html.append(f"<th>Cluster {cluster_number}</th>")
    html.append("</tr></thead><tbody>")

    for label, column in rows:
        html.append(f"<tr><td>{label}</td>")
        values = profile[column].tolist()
        levels = levels_for_clusters(values)

        for level in levels:
            css_class = {
                "Rendah": "tag-low",
                "Sedang": "tag-medium",
                "Tinggi": "tag-high",
                "Sangat Tinggi": "tag-very-high",
            }.get(level, "tag-low")
            html.append(
                f'<td><span class="tag {css_class}">{level}</span></td>'
            )
        html.append("</tr>")

    html.append("</tbody></table>")
    return "".join(html)


def panel_heading(title, subtitle):
    st.markdown(
        f'<div class="panel-title">{title}</div>'
        f'<div class="panel-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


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


def format_score(value):
    return "Tidak tersedia" if pd.isna(value) else f"{value:.2f}".replace(".", ",")


# ============================================================
# RINGKASAN UTAMA DAN PILIHAN GRAFIK ELBOW
# ============================================================
metric_columns = st.columns(4, gap="medium")

with metric_columns[0]:
    st.metric("Jumlah Campaign", f"{len(df):,}")

method_buttons = [
    ("K-Means", "kpi_kmeans", "button_kmeans_elbow"),
    ("CLARA", "kpi_clara", "button_clara_elbow"),
    ("K-Medoids", "kpi_kmedoids", "button_kmedoids_elbow"),
]

for index, (method_name, container_key, button_key) in enumerate(method_buttons, start=1):
    with metric_columns[index]:
        with st.container(key=container_key):
            if st.button(
                f"Jumlah Cluster {method_name}\n\n{K_OPTIMAL}",
                key=button_key,
                use_container_width=True,
            ):
                if st.session_state.get("show_elbow_method") == method_name:
                    st.session_state["show_elbow_method"] = None
                else:
                    st.session_state["show_elbow_method"] = method_name

selected_method = st.session_state.get("show_elbow_method")

if selected_method:
    st.markdown("<div style='height: 8px'></div>", unsafe_allow_html=True)
    with st.container(border=True, key="card_elbow_method"):
        panel_heading(
            "Penentuan Jumlah Cluster - Elbow Method",
            f"Dasar penentuan jumlah cluster untuk metode {selected_method}",
        )
        st.plotly_chart(
            fig_elbow,
            use_container_width=True,
            config={"displayModeBar": False},
        )
        st.success(
            f"Berdasarkan hasil Elbow Method, jumlah cluster yang digunakan adalah K = {K_OPTIMAL}."
        )
        st.caption(
            "Elbow Method dihitung menggunakan K-Means. Nilai K hasil penentuan "
            "tersebut digunakan secara konsisten pada K-Means, CLARA, dan K-Medoids."
        )

st.markdown("<div style='height: 8px'></div>", unsafe_allow_html=True)


# ============================================================
# VISUALISASI DISTRIBUSI - TIGA METODE
# ============================================================
method_results = [
    (
        "K-Means",
        df_kmeans,
        "Cluster_KMeans",
        "card_dist_kmeans",
        "Sebaran frekuensi campaign hasil partisi K-Means",
    ),
    (
        "CLARA",
        df_clara,
        "Cluster_CLARA",
        "card_dist_clara",
        "Sebaran frekuensi campaign hasil sampling medoid CLARA",
    ),
    (
        "K-Medoids",
        df_kmedoids,
        "Cluster_KMedoids",
        "card_dist_kmedoids",
        "Sebaran frekuensi campaign berdasarkan medoid seluruh data",
    ),
]

dist_columns = st.columns(3, gap="medium")
for column, (method_name, data, cluster_column, card_key, subtitle) in zip(
    dist_columns, method_results
):
    with column:
        with st.container(border=True, key=card_key):
            panel_heading(
                f"Distribusi Campaign ({method_name})",
                subtitle,
            )
            st.plotly_chart(
                make_distribution_chart(data, cluster_column),
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ============================================================
# VISUALISASI SCATTER - TIGA METODE
# ============================================================
scatter_cards = [
    ("K-Means", df_kmeans, "Cluster_KMeans", "card_scatter_kmeans"),
    ("CLARA", df_clara, "Cluster_CLARA", "card_scatter_clara"),
    ("K-Medoids", df_kmedoids, "Cluster_KMedoids", "card_scatter_kmedoids"),
]

scatter_columns = st.columns(3, gap="medium")
for column, (method_name, data, cluster_column, card_key) in zip(
    scatter_columns, scatter_cards
):
    with column:
        with st.container(border=True, key=card_key):
            panel_heading(
                f"Visualisasi Campaign ({method_name})",
                "Sumbu X: Total Pembukaan | Sumbu Y: Rata-rata per Bulan",
            )
            st.plotly_chart(
                make_scatter_chart(data, cluster_column),
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ============================================================
# PROFIL KARAKTERISTIK CLUSTER - TIGA METODE
# ============================================================
profile_cards = [
    (
        "K-Means",
        df_kmeans,
        "Cluster_KMeans",
        "card_profile_kmeans",
        "Interpretasi centroid terhadap metrik pembukaan rekening",
    ),
    (
        "CLARA",
        df_clara,
        "Cluster_CLARA",
        "card_profile_clara",
        "Interpretasi medoid berdasarkan metrik pembukaan rekening",
    ),
    (
        "K-Medoids",
        df_kmedoids,
        "Cluster_KMedoids",
        "card_profile_kmedoids",
        "Interpretasi medoid dari seluruh data campaign",
    ),
]

profile_columns = st.columns(3, gap="medium")
for column, (method_name, data, cluster_column, card_key, subtitle) in zip(
    profile_columns, profile_cards
):
    with column:
        with st.container(border=True, key=card_key):
            panel_heading(
                f"Profil Karakteristik ({method_name})",
                subtitle,
            )
            st.markdown(
                make_profile_html(data, cluster_column),
                unsafe_allow_html=True,
            )


# ============================================================
# EVALUASI - TIGA METODE
# ============================================================
evaluation_results = [
    ("K-Means", kmeans_silhouette, kmeans_dbi, "card_eval_kmeans"),
    ("CLARA", clara_silhouette, clara_dbi, "card_eval_clara"),
    ("K-Medoids", kmedoids_silhouette, kmedoids_dbi, "card_eval_kmedoids"),
]

eval_columns = st.columns(3, gap="medium")
for column, (method_name, silhouette, dbi, card_key) in zip(
    eval_columns, evaluation_results
):
    with column:
        with st.container(border=True, key=card_key):
            panel_heading(f"Evaluasi {method_name}", f"k = {K_OPTIMAL}")
            score_columns = st.columns(2, gap="small")
            with score_columns[0]:
                evaluation_card(
                    "Silhouette Score",
                    format_score(silhouette),
                    "Semakin mendekati 1 semakin baik",
                )
            with score_columns[1]:
                evaluation_card(
                    "Davies-Bouldin Index (DBI)",
                    format_score(dbi),
                    "Semakin kecil semakin baik",
                )


# ============================================================
# FITUR TAMBAHAN ADMIN DAN MANAGER
# ============================================================
if can_access_manager_features:
    st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)
    st.markdown(
        "<h3 style='color:#08294A;'>Analisis dan Perbandingan Clustering</h3>",
        unsafe_allow_html=True,
    )
    st.caption(
        "Bagian ini menyediakan perbandingan evaluasi, ringkasan karakteristik "
        "campaign, dan unduhan laporan."
    )

    # Perbandingan evaluasi lebih tepat untuk membandingkan kualitas metode.
    with st.container(border=True, key="card_manager_comparison"):
        panel_heading(
            "Perbandingan Hasil Tiga Metode",
            "Perbandingan distribusi cluster dan nilai evaluasi setiap metode",
        )

        comparison_rows = []
        for method_name, data, cluster_column, silhouette, dbi in [
            ("K-Means", df_kmeans, "Cluster_KMeans", kmeans_silhouette, kmeans_dbi),
            ("CLARA", df_clara, "Cluster_CLARA", clara_silhouette, clara_dbi),
            ("K-Medoids", df_kmedoids, "Cluster_KMedoids", kmedoids_silhouette, kmedoids_dbi),
        ]:
            counts = (
                data[cluster_column]
                .value_counts()
                .reindex(range(1, K_OPTIMAL + 1), fill_value=0)
            )
            comparison_rows.append(
                {
                    "Metode": method_name,
                    "Jumlah Campaign": len(data),
                    "Distribusi Cluster": " | ".join(
                        f"C{i}: {int(counts.loc[i])}"
                        for i in range(1, K_OPTIMAL + 1)
                    ),
                    "Silhouette Score": silhouette,
                    "DBI": dbi,
                }
            )

        comparison_df = pd.DataFrame(comparison_rows)
        comparison_display = comparison_df.copy()
        comparison_display["Silhouette Score"] = comparison_display[
            "Silhouette Score"
        ].map(format_score)
        comparison_display["DBI"] = comparison_display["DBI"].map(format_score)
        st.dataframe(
            comparison_display,
            use_container_width=True,
            hide_index=True,
        )
        st.caption(
            "Nomor cluster pada setiap algoritma merupakan label hasil pengelompokan "
            "masing-masing metode. Cluster 1 pada satu metode tidak otomatis setara "
            "dengan Cluster 1 pada metode lainnya. Oleh karena itu, perbandingan kualitas "
            "metode dilihat melalui Silhouette Score dan DBI."
        )

    # Ringkasan profil setiap metode
    with st.container(border=True, key="card_manager_summary"):
        panel_heading(
            "Ringkasan Analisis Campaign",
            "Ringkasan distribusi dan karakteristik hasil clustering",
        )

        summary_methods = [
            ("K-Means", df_kmeans, "Cluster_KMeans"),
            ("CLARA", df_clara, "Cluster_CLARA"),
            ("K-Medoids", df_kmedoids, "Cluster_KMedoids"),
        ]
        summary_columns = st.columns(3, gap="small")

        for column, (method_name, data, cluster_column) in zip(
            summary_columns, summary_methods
        ):
            with column:
                st.markdown(f"**Hasil {method_name}**")
                cluster_counts = (
                    data[cluster_column]
                    .value_counts()
                    .reindex(range(1, K_OPTIMAL + 1), fill_value=0)
                )
                largest_cluster = int(cluster_counts.idxmax())
                largest_count = int(cluster_counts.max())
                st.write(
                    f"Jumlah campaign terbanyak berada pada Cluster "
                    f"{largest_cluster}, yaitu {largest_count} campaign."
                )

                profile_summary = (
                    data.groupby(cluster_column)
                    .agg(
                        total_opening=("Total_Opening", "mean"),
                        monthly_opening=("Average_Opening_per_Month", "mean"),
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
                st.dataframe(
                    profile_summary.rename(
                        columns={
                            "total_opening": "Rata-rata Total",
                            "monthly_opening": "Rata-rata Bulanan",
                            "livin_percentage": "% Livin",
                            "web_percentage": "% Web",
                        }
                    ).round(2),
                    use_container_width=True,
                )

    # Download laporan Excel
    with st.container(border=True, key="card_manager_download"):
        panel_heading(
            "Download Laporan Clustering",
            "Unduh hasil pengelompokan campaign dalam format Excel",
        )

        report_buffer = io.BytesIO()
        report_assignments = df[
            ["Nama_Campaign", *FEATURE_COLUMNS]
        ].copy()

        report_assignments["Cluster_KMeans"] = df_kmeans[
            "Cluster_KMeans"
        ].values
        report_assignments["Cluster_CLARA"] = df_clara[
            "Cluster_CLARA"
        ].values
        report_assignments["Jarak_ke_Medoid_CLARA"] = df_clara[
            "Jarak_ke_Medoid_CLARA"
        ].values
        report_assignments["Cluster_KMedoids"] = df_kmedoids[
            "Cluster_KMedoids"
        ].values
        report_assignments["Jarak_ke_Medoid_KMedoids"] = df_kmedoids[
            "Jarak_ke_Medoid_KMedoids"
        ].values

        def make_profile_report(data, cluster_column):
            result = (
                data.groupby(cluster_column)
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
            result["Persentase_Web"] = 100 - result["Persentase_Livin"]
            return result

        profile_kmeans = make_profile_report(
            df_kmeans, "Cluster_KMeans"
        )
        profile_clara = make_profile_report(
            df_clara, "Cluster_CLARA"
        )
        profile_kmedoids = make_profile_report(
            df_kmedoids, "Cluster_KMedoids"
        )

        evaluation_report = pd.DataFrame(
            [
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
                {
                    "Metode": "K-Medoids",
                    "Jumlah_Cluster": K_OPTIMAL,
                    "Silhouette_Score": kmedoids_silhouette,
                    "Davies_Bouldin_Index": kmedoids_dbi,
                },
            ]
        )

        clara_history_report = pd.DataFrame(clara_history)
        medoid_kmedoids_report = pd.DataFrame(
            {
                "Campaign Medoid": kmedoids_campaigns,
                "Indeks Data": best_kmedoids_indices,
            }
        )
        medoid_clara_report = pd.DataFrame(
            {
                "Campaign Medoid": clara_medoids_campaigns,
                "Indeks Data": best_medoids_global,
            }
        )

        with pd.ExcelWriter(report_buffer, engine="openpyxl") as writer:
            report_assignments.to_excel(
                writer, sheet_name="Hasil Clustering", index=False
            )
            comparison_df.to_excel(
                writer, sheet_name="Perbandingan", index=False
            )
            profile_kmeans.to_excel(
                writer, sheet_name="Profil K-Means", index=False
            )
            profile_clara.to_excel(
                writer, sheet_name="Profil CLARA", index=False
            )
            profile_kmedoids.to_excel(
                writer, sheet_name="Profil K-Medoids", index=False
            )
            evaluation_report.to_excel(
                writer, sheet_name="Evaluasi", index=False
            )
            clara_history_report.to_excel(
                writer, sheet_name="Riwayat CLARA", index=False
            )
            medoid_kmedoids_report.to_excel(
                writer, sheet_name="Medoid K-Medoids", index=False
            )
            medoid_clara_report.to_excel(
                writer, sheet_name="Medoid CLARA", index=False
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
