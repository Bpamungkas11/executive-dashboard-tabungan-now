import sys
from pathlib import Path

import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parents[1]

if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from utils import get_all_users, create_user

# VALIDASI AKSES ADMIN
current_user = st.session_state.get("user", {})

if (
    not st.session_state.get("authenticated")
    or current_user.get("role") != "Admin"
):
    st.error("Anda tidak memiliki akses ke halaman ini.")
    st.stop()

# STYLE
st.markdown(
    """
    <style>
        .stApp {
            background-color: #F4F7FB;
        }

        h1, h2, h3 {
            color: #062747;
        }

        /* CARD DAFTAR AKUN DAN TAMBAH AKUN */
        .st-key-account-list-card,
        .st-key-account-form-card {
            background: #FFFFFF;
            border: 1px solid #E8EDF3;
            border-radius: 12px;
            padding: 18px;
        }

        /* TABEL DAFTAR AKUN */
        .st-key-account-list-card div[data-testid="stDataFrame"] {
            background: transparent;
            border: none;
        }

        /* FORM TAMBAH AKUN */
        .st-key-account-form-card div[data-testid="stForm"] {
            background: transparent;
            border: none;
            padding: 0;
        }

        /* HILANGKAN PETUNJUK ENTER */
        .st-key-account-form-card [data-testid="InputInstructions"] {
            display: none !important;
        }

        /* BORDER NORMAL USERNAME DAN PASSWORD */
        .st-key-account-form-card [data-testid="stTextInputRootElement"] {
            border: 1px solid transparent !important;
            box-shadow: none !important;
            outline: none !important;
        }

        /* KETIKA INPUT AKTIF */
        .st-key-account-form-card [data-testid="stTextInputRootElement"]:focus-within {
            border: 1px solid transparent !important;
            box-shadow: none !important;
            outline: none !important;
        }

        /* KETIKA MOUSE DIARAHKAN */
        .st-key-account-form-card [data-testid="stTextInputRootElement"]:hover {
            border-color: transparent !important;
        }

        /* ROLE / SELECTBOX */
        .st-key-account-form-card [data-baseweb="select"]:focus-within > div {
            border-color: #D8E4FF !important;
            box-shadow: none !important;
            outline: none !important;
        }

        /* HILANGKAN BORDER MERAH ROLE */
        .st-key-account-form-card [data-testid="stSelectbox"] [role="group"] {
            border-color: transparent !important;
            box-shadow: none !important;
            outline: none !important;
        }

        /* KETIKA ROLE AKTIF */
        .st-key-account-form-card [data-testid="stSelectbox"] [role="group"][data-focus-within="true"] {
            border-color: transparent !important;
            box-shadow: none !important;
            outline: none !important;
        }

        /* KETIKA MOUSE DIARAHKAN KE ROLE */
        .st-key-account-form-card [data-testid="stSelectbox"] [role="group"]:hover {
            border-color: transparent !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# DAFTAR AKUN
with st.container(key="account-list-card"):
    st.subheader("Daftar Akun")

    try:
        users = get_all_users()

        if users.empty:
            st.info("Belum ada akun yang terdaftar.")

        else:
            display_users = users[
                ["Username", "Role"]
            ].copy()

            display_users.insert(
                0,
                "No.",
                range(1, len(display_users) + 1),
            )

            st.dataframe(
                display_users,
                use_container_width=True,
                hide_index=True,
            )

    except Exception as error:
        st.error(f"Gagal mengambil daftar akun: {error}")
        st.stop()

# TAMBAH AKUN
with st.container(key="account-form-card"):
    st.subheader("Tambah Akun")

    with st.form(
        "add_account_form",
        clear_on_submit=True,
    ):
        new_username = st.text_input(
            "Username",
            placeholder="Masukkan username",
        )

        new_password = st.text_input(
            "Password",
            type="password",
            placeholder="Minimal 8 karakter",
        )

        new_role = st.selectbox(
            "Role",
            options=[
                "Admin",
                "Manager",
                "Staff",
            ],
        )

        submitted = st.form_submit_button(
            "Tambah Akun",
            type="primary",
        )

# SIMPAN AKUN
if submitted:
    if not new_username.strip() or not new_password:
        st.error("Username dan password wajib diisi.")

    elif len(new_password) < 8:
        st.error("Password minimal 8 karakter.")

    else:
        try:
            create_user(
                new_username.strip(),
                new_password,
                new_role,
            )

            st.success(
                f"Akun {new_username.strip()} berhasil ditambahkan."
            )

            st.rerun()

        except ValueError as error:
            st.warning(str(error))

        except Exception as error:
            st.error(f"Gagal menambahkan akun: {error}")
