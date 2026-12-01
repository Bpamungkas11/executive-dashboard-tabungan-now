import base64
import html
from pathlib import Path

import streamlit as st

from utils import load_dashboard_data

# MENGAMBIL DATA DASHBOARD
df = load_dashboard_data()

# KONFIGURASI APLIKASI
st.set_page_config(
    page_title="Executive Visual Dashboard - Tabungan NOW",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# LOKASI LOGO MANDIRI
APP_DIR = Path(__file__).resolve().parent
LOGO_PATH = APP_DIR / "assets" / "Bank_Mandiri_logo.png"

with open(LOGO_PATH, "rb") as logo_file:
    logo_base64 = base64.b64encode(logo_file.read()).decode("utf-8")

# STYLE GLOBAL
st.markdown(
    """
    <style>
    :root {
        --navy: #062747;
        --blue: #0866C6;
        --page-bg: #F4F7FB;
        --border: #E8EDF3;
    }

    .stApp {
        background: var(--page-bg);
    }

    .prototype-topbar {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        height: 59px;
        background: #062747;
        border-bottom: 1px solid #163B5E;
        z-index: 999990;
        display: flex;
        align-items: center;
        padding: 0 16px;
        box-sizing: border-box;
        color: #FFFFFF;
        box-shadow: 0 2px 5px rgba(0,0,0,.08);
    }

    .prototype-brand {
        width: 72px;
        height: 40px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: transparent;
        border: none;
        border-radius: 0;
        margin-right: 12px;
        box-sizing: border-box;
        overflow: hidden;
        flex-shrink: 0;
    }

    .prototype-brand img {
        display: block;
        width: 64px;
        height: auto;
        max-height: 30px;
        object-fit: contain;
    }

    .prototype-divider {
        height: 27px;
        width: 1px;
        background: rgba(255,255,255,.22);
        margin-right: 12px;
        flex-shrink: 0;
    }

    .prototype-heading {
        display: flex;
        flex-direction: column;
        line-height: 1.2;
    }

    .prototype-heading strong {
        font-size: 12px;
        font-weight: 700;
        color: #FFFFFF;
    }

    .prototype-heading span {
        font-size: 9px;
        color: #A9BCD0;
        margin-top: 2px;
    }

    .prototype-user {
        margin-left: auto;
        min-width: 28px;
        height: 28px;
        padding: 0 8px;
        border-radius: 16px;
        background: #001B33;
        color: #FFFFFF;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 10px;
    }

    section[data-testid="stSidebar"] {
        background: #FFFFFF;
        width: 190px !important;
        min-width: 136px !important;
        z-index: 100;
    }

    section[data-testid="stSidebar"][aria-expanded="true"] {
        display: block !important;
        visibility: visible !important;
    }

    .sidebar-menu-label {
        font-size: 9px;
        font-weight: 700;
        letter-spacing: .35px;
        margin: 3px 0 8px 5px;
    }

    /* FOOTER SIDEBAR: DOWNLOAD DAN DESKRIPSI */
    .st-key-sidebar_footer {
        position: fixed;
        left: 12px;
        bottom: 75px;
        width: 166px;
        z-index: 999998;
        background: #FFFFFF;
        padding: 0;
    }

    /* TOMBOL DOWNLOAD BUKU PANDUAN */
    .st-key-sidebar_footer [data-testid="stDownloadButton"] {
        width: 100%;
    }

    .st-key-sidebar_footer [data-testid="stDownloadButton"] button {
        width: 100%;
        min-height: 38px !important;
        font-size: 10px !important;
        border-radius: 8px !important;
    }

    /* KOTAK TENTANG APLIKASI */
    .sidebar-app-description {
        width: 100%;
        box-sizing: border-box;
        padding: 10px;
        background: #F4F7FB;
        border: 1px solid #E8EDF3;
        border-radius: 8px;
        color: #344054;
        font-size: 10px;
        line-height: 1.5;
    }

    .sidebar-app-description .sidebar-info-title {
        font-size: 9px;
        font-weight: 700;
        letter-spacing: .35px;
        color: #667085;
        margin: 0 0 8px 0;
        text-align: center;
    }

    .sidebar-app-description p {
        margin: 0;
        font-size: 10px;
        line-height: 1.5;
        text-align: center;
    }

    section[data-testid="stSidebar"] a {
        border-radius: 7px !important;
        padding: 7px 7px !important;
        font-size: 10px !important;
        color: #0866C6 !important;
        min-height: 30px;
    }

    /* TOMBOL KELUAR DI BAGIAN PALING BAWAH SIDEBAR */
    .st-key-logout_button {
        position: fixed;
        bottom: 12px;
        left: 12px;
        width: 166px;
        z-index: 999999;
        margin: 0;
    }

    .st-key-logout_button button {
        width: 100% !important;
        background: transparent !important;
        color: #F04444 !important;
        border: none !important;
        box-shadow: none !important;
        font-size: 10px !important;
        font-weight: 500 !important;
        padding: 5px 8px !important;
        min-height: 30px !important;
        justify-content: flex-start !important;
    }

    .st-key-logout_button button:hover {
        background: #FFF1F1 !important;
        color: #D92D20 !important;
    }

    [data-testid="stMain"] {
        padding-top: 59px;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1500px;
        padding-top: 8px;
        padding-bottom: 18px;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    @media (max-width: 700px) {
        section[data-testid="stSidebar"] {
            min-width: 120px !important;
            max-width: 120px !important;
            width: 120px !important;
        }

        .prototype-heading strong {
            font-size: 11px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# CEK LOGIN
authenticated = st.session_state.get("authenticated", False)

if not authenticated:
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {
            display: none !important;
        }

        [data-testid="stSidebarCollapsedControl"] {
            display: none !important;
        }

        [data-testid="stMain"] {
            margin-left: 0 !important;
            padding-left: 0 !important;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 100% !important;
            padding-left: 0 !important;
            padding-right: 0 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    login_page = st.Page(
        "pages/0_Login.py",
        title="Login",
        default=True,
    )

    navigation = st.navigation(
        [login_page],
        position="hidden",
    )

    navigation.run()

    st.stop()

# INFORMASI PENGGUNA
current_user = st.session_state.get("user", {})

role = current_user.get("role")

username = current_user.get("username")

if role not in ("Admin", "Manager", "Staff") or not username:
    st.session_state.clear()
    st.rerun()

pages = [
    st.Page(
        "pages/1_Monitoring.py",
        title="Dashboard",
        default=True,
    ),
    st.Page(
        "pages/2_Clustering.py",
        title="Clustering",
    ),
]

if role == "Admin":
    pages.append(
        st.Page(
            "pages/3_Mengelola_Data.py",
            title="Mengelola Akun",
        )
    )

navigation = st.navigation(
    pages,
    position="hidden",
)

page_information = {
    "Monitoring": {
        "title": "Executive Visual Dashboard",
        "subtitle": "Pemantauan Pembukaan Rekening Tabungan NOW",
    },
    "Clustering": {
        "title": "Clustering Campaign",
        "subtitle": (
            "Clustering Campaign Marketing Berdasarkan "
            "Karakteristik Pembukaan Rekening"
        ),
    },
    "Mengelola Akun": {
        "title": "Manajemen Akun",
        "subtitle": "Pengelolaan Akun Pengguna dan Hak Akses Dashboard",
    },
}

current_page_title = navigation.title

topbar_info = page_information.get(
    current_page_title,
    page_information["Monitoring"],
)

safe_username = html.escape(str(username))
safe_title = html.escape(topbar_info["title"])
safe_subtitle = html.escape(topbar_info["subtitle"])

topbar_html = f"""
<div class="prototype-topbar">

    <div class="prototype-brand">
        <img src="data:image/webp;base64,{logo_base64}" alt="Bank Mandiri">
    </div>

    <div class="prototype-divider"></div>

    <div class="prototype-heading">
        <strong>{safe_title}</strong>
        <span>{safe_subtitle}</span>
    </div>

    <div class="prototype-user">
        {safe_username}
    </div>

</div>
"""

st.html(topbar_html)

# SIDEBAR
with st.sidebar:
    st.markdown(
        '<div class="sidebar-menu-label">MENU</div>',
        unsafe_allow_html=True,
    )

    st.page_link(
        "pages/1_Monitoring.py",
        label="Dashboard",
    )

    st.page_link(
        "pages/2_Clustering.py",
        label="Clustering",
    )

    if role == "Admin":
        st.page_link(
            "pages/3_Mengelola_Data.py",
            label="Mengelola Akun",
        )

    
    # BAGIAN BAWAH SIDEBAR
    USER_MANUAL_PATH = APP_DIR / "assets" / "User_Manual_Book.pdf"

    with st.container(key="sidebar_footer"):

        # TOMBOL DOWNLOAD BUKU PANDUAN
        if USER_MANUAL_PATH.exists():
            with open(USER_MANUAL_PATH, "rb") as manual_file:
                st.download_button(
                    label="Download Buku Panduan",
                    data=manual_file.read(),
                    file_name="User_Manual_Book.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="download_user_manual",
                )
        else:
            st.caption("User Manual Book belum tersedia.")

        # DESKRIPSI APLIKASI
        st.markdown(
            """
            <div class="sidebar-app-description">
                <div class="sidebar-info-title">
                    TENTANG APLIKASI
                </div>
                <p>
                    Selamat datang di Executive Visual Dashboard
                    Pembukaan Rekening Tabungan NOW.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # TOMBOL KELUAR
    if st.button(
        "Keluar",
        key="logout_button",
        use_container_width=False,
    ):
        st.session_state.clear()
        st.rerun()

navigation.run()
