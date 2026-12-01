import sys
from pathlib import Path
import streamlit as st

# 1. IMPORT UTILITIES
DASHBOARD_DIR = Path(__file__).resolve().parents[1]

if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from utils import authenticate_user, count_users, create_user

# 2. STYLE HALAMAN LOGIN
st.markdown(
    """
    <style>

    /* Background utama */
    .stApp {
        background-color: #062747;
    }

    /* Menghilangkan header Streamlit */
    header[data-testid="stHeader"] {
        display: none;
    }

    #MainMenu,
    footer {
        visibility: hidden;
    }

    /* Mengatur area utama */
    [data-testid="stMain"] {
        background-color: #062747;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 100%;
        padding: 0 15px 20px 15px;
    }

    /* Posisi kartu login */
    .st-key-login-card {
    background-color: #F0F4F9;
    border: none;
    border-radius: 12px;
    width: 100%;
    max-width: 380px;
    margin: 0 auto;
    padding: 24px 14px 18px 14px;
    box-shadow: none;
    }

    /* Judul login */
    .login-title {
        text-align: center;
        color: #061B35;
        font-size: 30px;
        font-weight: 700;
        margin: 0 0 18px 0;
        line-height: 1.2;
    }

    /* Label input */
    .st-key-login-card label {
        color: #07182B;
        font-size: 10px;
        font-weight: 50;
    }

    /* Input username dan password */
    .st-key-login-card [data-testid="stTextInputRootElement"] {
        background-color: #D8E4FF;
        border: 1px solid #D8E4FF;
        outline: none;
        box-shadow: none;
    }

    /* Saat input diklik atau aktif */
    .st-key-login-card [data-testid="stTextInputRootElement"]:focus-within {
        background-color: #D8E4FF;
        border: 1px solid #D8E4FF;
        outline: none;
        box-shadow: none;
    }

    /* Teks di dalam input */
    .st-key-login-card [data-testid="stTextInputRootElement"] input {
        background-color: transparent;
        color: #062747;
        font-size: 11px;
    }

    /* Jarak antar elemen */
    .st-key-login-card [data-testid="stForm"] {
    border: none;
    padding: 0 5 0 5;
    box-shadow: none;
    }

    /* Tombol masuk */
    .st-key-login-card div[data-testid="stFormSubmitButton"] {
        display: flex;
        justify-content: center;
        margin-top: 10px;
    }

    .st-key-login-card div[data-testid="stFormSubmitButton"] button {
        width: 96px;
        min-height: 25px;
        height: 25px;
        padding: 10 10px;
        background-color: #062747;
        color: #FFFFFF;
        border: none;
        border-radius: 5px;
        font-size: 10px;
        font-weight: 500;
    }

    .st-key-login-card div[data-testid="stFormSubmitButton"] button:hover {
        background-color: #0A416F;
        color: #FFFFFF;
    }

    /* Pesan error login */
    .st-key-login-card ~ div [data-testid="stAlert"],
    div[data-testid="stAlert"] {
        font-size: 11px;
        max-width: 380px;
        width: 100%;
        margin-left: auto;
        margin-right: auto;
        box-sizing: border-box;
    }

    /* Form pembuatan Admin pertama */
    .st-key-login-card h3 {
        color: #062747;
        font-size: 19px;
        text-align: center;
    }

    /* Responsif */
    @media (max-width: 600px) {
        .login-title {
            font-size: 26px;
        }

        .st-key-login-card {
            padding: 20px 12px;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# 3. PEMERIKSAAN SESSION
if st.session_state.get("authenticated"):
    st.rerun()

# 4. KARTU LOGIN
def render_first_admin():

    with st.container(key="login-card"):

        st.markdown(
            '<div class="login-title">Buat Admin</div>',
            unsafe_allow_html=True,
        )

        with st.form("first_admin_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password",
            )

            confirm_password = st.text_input(
                "Konfirmasi Password",
                type="password",
            )

            submitted = st.form_submit_button(
                "Buat Admin",
                use_container_width=True,
            )

    if submitted:

        if not username.strip() or not password:
            st.error("Username dan password wajib diisi.")

        elif len(password) < 8:
            st.error("Password minimal 8 karakter.")

        elif password != confirm_password:
            st.error("Konfirmasi password tidak sama.")

        else:

            try:

                create_user(
                    username.strip(),
                    password,
                    "Admin",
                )

                st.success(
                    "Akun Admin berhasil dibuat. Silakan login."
                )

                st.rerun()

            except Exception as error:
                st.error(f"Gagal membuat akun Admin: {error}")

# 5. FORM LOGIN
def render_login():

    with st.container(key="login-card"):

        st.markdown(
            '<div class="login-title">Login</div>',
            unsafe_allow_html=True,
        )

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password",
            )

            submitted = st.form_submit_button(
                "Masuk",
                use_container_width=True,
            )

    if submitted:

        try:

            user = authenticate_user(
                username.strip(),
                password,
            )

            if user:

                st.session_state["authenticated"] = True
                st.session_state["user"] = user

                st.rerun()

            else:

                st.error(
                    "Username atau password salah, "
                    "atau akun tidak aktif."
                )

        except Exception as error:

            st.error(
                f"Gagal melakukan login: {error}"
            )

# 6. POSISI KARTU DI TENGAH LAYAR
st.markdown(
    '<div style="height: 15vh;"></div>',
    unsafe_allow_html=True,
)

left, center, right = st.columns(
    [1, 1, 1],
    gap="small",
)

with center:

    try:

        total_users = count_users()

    except Exception as error:

        st.error(
            f"Tidak dapat terhubung ke database: {error}"
        )

        st.stop()

    if total_users == 0:

        render_first_admin()

    else:

        render_login()