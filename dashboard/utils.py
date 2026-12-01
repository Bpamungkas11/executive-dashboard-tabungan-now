import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

try:
    import streamlit as st
except Exception:
    st = None


# ==================================================
# KONFIGURASI DATABASE & DEPLOY FALLBACK
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)

CSV_CACHE_DIR = PROJECT_ROOT / "data" / "cache"
MAIN_CSV_PATH = PROJECT_ROOT / "database" / "dhsd_tabnow.csv"
FALLBACK_USERS_FILE = PROJECT_ROOT / "data" / "fallback_users.json"


def _get_config(key: str, default=None):
    """Ambil konfigurasi dari Streamlit secrets dulu, lalu env/.env, lalu default."""
    if st is not None:
        try:
            if key in st.secrets:
                val = st.secrets[key]
                if val is not None and str(val).strip() != "":
                    return str(val).strip()
        except Exception:
            pass

    env_val = os.getenv(key)
    if env_val is not None and str(env_val).strip() != "":
        return str(env_val).strip()

    return default


def _is_mysql_enabled() -> bool:
    """Cek apakah koneksi MySQL diaktifkan."""
    flag = str(_get_config("DISABLE_MYSQL", "0")).strip().lower()
    if flag in ("1", "true", "yes", "on"):
        return False
    return True


def get_connection():
    return mysql.connector.connect(
        host=_get_config("DB_HOST", "localhost"),
        port=int(_get_config("DB_PORT", 3306)),
        database=_get_config("DB_NAME", "dhsd_tabnow"),
        user=_get_config("DB_USER", "root"),
        password=_get_config("DB_PASSWORD", ""),
        connection_timeout=5,
    )


def _read_csv_safe(csv_file: Path) -> pd.DataFrame:
    """Membaca CSV dengan mencoba beberapa separator umum."""
    for sep in (",", ";", "\t"):
        try:
            df_try = pd.read_csv(csv_file, sep=sep)
            if not df_try.empty and len(df_try.columns) > 1:
                return df_try
        except Exception:
            continue
    return pd.read_csv(csv_file)


def _load_csv_fallback(cache_csv_path: Path) -> pd.DataFrame:
    """Baca CSV cache spesifik query jika ada; jika tidak ada, baca database/dhsd_tabnow.csv."""
    if cache_csv_path.exists():
        return _read_csv_safe(cache_csv_path)
    if MAIN_CSV_PATH.exists():
        return _read_csv_safe(MAIN_CSV_PATH)
    raise FileNotFoundError(
        f"Koneksi MySQL gagal dan file CSV tidak ditemukan di {cache_csv_path} maupun {MAIN_CSV_PATH}."
    )


# ==================================================
# LOAD DASHBOARD DATA - MYSQL & CSV FALLBACK
# ==================================================

def load_dashboard_data(
    query="SELECT * FROM fact_pembukaan;",
    params=None
) -> pd.DataFrame:
    """
    Mengambil data dari MySQL dan menyimpannya ke CSV cache.
    Jika koneksi MySQL gagal atau dinonaktifkan, otomatis fallback ke CSV.
    """
    query_key = hashlib.sha256(
        (query + repr(params)).encode("utf-8")
    ).hexdigest()[:16]

    csv_path = CSV_CACHE_DIR / f"dashboard_{query_key}.csv"

    if not _is_mysql_enabled():
        return _load_csv_fallback(csv_path)

    connection = None

    try:
        connection = get_connection()
        df = pd.read_sql(
            query,
            connection,
            params=params
        )
    except Exception:
        try:
            return _load_csv_fallback(csv_path)
        except Exception as csv_error:
            raise RuntimeError(
                "Koneksi MySQL gagal dan file CSV fallback tidak dapat dibaca."
            ) from csv_error
    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass

    try:
        CSV_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        df.to_csv(
            csv_path,
            index=False,
            encoding="utf-8-sig"
        )
    except Exception:
        pass

    return df


# ==================================================
# READ QUERY
# ==================================================

def read_query(query, params=None) -> pd.DataFrame:
    return load_dashboard_data(query, params)


# ==================================================
# FILTER OPTIONS
# ==================================================

def get_filter_options():
    query = """
        SELECT
            MIN(Tanggal) AS tanggal_awal,
            MAX(Tanggal) AS tanggal_akhir
        FROM dim_date
    """
    date_data = read_query(query)

    campaign_query = """
        SELECT Nama_Campaign
        FROM dim_campaign
        ORDER BY Nama_Campaign
    """
    campaign_data = read_query(campaign_query)

    return date_data, campaign_data


# ==================================================
# CAMPAIGN SUMMARY
# ==================================================

def get_campaign_summary() -> pd.DataFrame:
    query = """
        SELECT
            c.Nama_Campaign,
            COUNT(f.Opening_ID) AS Total_Opening
        FROM fact_pembukaan f
        JOIN dim_campaign c
            ON f.Campaign_ID = c.Campaign_ID
        GROUP BY c.Campaign_ID, c.Nama_Campaign
        ORDER BY Total_Opening DESC
    """
    return read_query(query)


# ==================================================
# CHANNEL SUMMARY
# ==================================================

def get_channel_summary() -> pd.DataFrame:
    query = """
        SELECT
            m.Nama_Media,
            COUNT(f.Opening_ID) AS Total_Opening
        FROM fact_pembukaan f
        JOIN dim_media m
            ON f.Media_ID = m.Media_ID
        GROUP BY m.Media_ID, m.Nama_Media
        ORDER BY Total_Opening DESC
    """
    return read_query(query)


# ==================================================
# MONITORING DATA
# ==================================================

def get_monitoring_data() -> pd.DataFrame:
    query = """
        SELECT
            d.Tanggal,
            c.Nama_Campaign,
            COUNT(f.Opening_ID) AS Total_Opening
        FROM fact_pembukaan f
        JOIN dim_date d
            ON f.Date_ID = d.Date_ID
        JOIN dim_campaign c
            ON f.Campaign_ID = c.Campaign_ID
        GROUP BY
            d.Tanggal,
            c.Campaign_ID,
            c.Nama_Campaign
        ORDER BY d.Tanggal
    """
    return read_query(query)


# ==================================================
# CLUSTERING DATA
# ==================================================

def get_campaign_clustering_data() -> pd.DataFrame:
    query = """
        SELECT
            c.Campaign_ID,
            c.Nama_Campaign,
            COUNT(f.Opening_ID) AS Total_Opening,

            COUNT(f.Opening_ID) /
            NULLIF(
                COUNT(DISTINCT LEFT(CAST(d.Tanggal AS CHAR), 7)),
                0
            ) AS Average_Opening_per_Month,

            (
                SUM(
                    CASE
                        WHEN m.Nama_Media = 'Livin'
                        THEN 1
                        ELSE 0
                    END
                ) / NULLIF(COUNT(f.Opening_ID), 0)
            ) * 100 AS Persentase_Livin

        FROM fact_pembukaan f
        JOIN dim_campaign c
            ON f.Campaign_ID = c.Campaign_ID
        JOIN dim_date d
            ON f.Date_ID = d.Date_ID
        JOIN dim_media m
            ON f.Media_ID = m.Media_ID

        GROUP BY
            c.Campaign_ID,
            c.Nama_Campaign

        ORDER BY c.Nama_Campaign
    """
    return read_query(query)


# ==================================================
# AUTENTIKASI DAN PENGELOLAAN AKUN
# ==================================================

PASSWORD_ITERATIONS = 310_000

VALID_ROLES = ("Admin", "Manager", "Staff")

FALLBACK_USERS = {
    "bintang": {"user_id": 1, "username": "bintang", "password": "adminpertama", "role": "Admin"},
    "yogi": {"user_id": 2, "username": "yogi", "password": "managerpertama", "role": "Manager"},
    "tomy": {"user_id": 3, "username": "tomy", "password": "staffpertama", "role": "Staff"},
}


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    )
    return (
        f"pbkdf2_sha256${PASSWORD_ITERATIONS}"
        f"${salt.hex()}${digest.hex()}"
    )


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations, salt_hex, digest_hex = stored_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            int(iterations),
        )
        return hmac.compare_digest(
            digest.hex(),
            digest_hex
        )
    except (ValueError, TypeError, AttributeError):
        return False


def _load_fallback_users_store() -> dict:
    users = {}
    for key, val in FALLBACK_USERS.items():
        users[key.lower()] = {
            "user_id": val["user_id"],
            "username": val["username"],
            "password": val["password"],
            "role": val["role"],
            "password_hash": hash_password(val["password"]),
        }

    if FALLBACK_USERS_FILE.exists():
        try:
            data = json.loads(FALLBACK_USERS_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                for item in data:
                    uname = (item.get("username") or "").strip()
                    if not uname:
                        continue
                    ukey = uname.lower()
                    users[ukey] = {
                        "user_id": int(item.get("user_id", len(users) + 1)),
                        "username": uname,
                        "password": item.get("password"),
                        "role": item.get("role", "Staff"),
                        "password_hash": item.get("password_hash") or hash_password(item.get("password", "password123")),
                    }
        except Exception:
            pass

    return users


def _save_fallback_users_store(users_dict: dict):
    FALLBACK_USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = list(users_dict.values())
    FALLBACK_USERS_FILE.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def count_users() -> int:
    if not _is_mysql_enabled():
        return len(_load_fallback_users_store())
    try:
        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            return int(cursor.fetchone()[0])
        finally:
            cursor.close()
            connection.close()
    except Exception:
        return len(_load_fallback_users_store())


def authenticate_user(username: str, password: str):
    user_key = (username or "").strip().lower()

    def _check_fallback():
        store = _load_fallback_users_store()
        u = store.get(user_key)
        if not u:
            return None
        if u.get("password") is not None and password == u.get("password"):
            return {"user_id": u["user_id"], "username": u["username"], "role": u["role"]}
        if u.get("password_hash") and verify_password(password, u["password_hash"]):
            return {"user_id": u["user_id"], "username": u["username"], "role": u["role"]}
        return None

    if not _is_mysql_enabled():
        return _check_fallback()

    try:
        connection = get_connection()
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT User_ID, Username, Password_Hash, Role
                FROM users
                WHERE Username = %s
                AND Is_Active = 1
                LIMIT 1
                """,
                (username,),
            )
            user = cursor.fetchone()
            if not user:
                return _check_fallback()

            if not verify_password(password, user["Password_Hash"]):
                return None

            return {
                "user_id": user["User_ID"],
                "username": user["Username"],
                "role": user["Role"],
            }
        finally:
            cursor.close()
            connection.close()
    except Exception:
        return _check_fallback()


def create_user(username: str, password: str, role: str):
    username = (username or "").strip()
    if not username:
        raise ValueError("Username wajib diisi.")
    if len(username) > 100:
        raise ValueError("Username maksimal 100 karakter.")
    if len(password) < 8:
        raise ValueError("Password minimal 8 karakter.")
    if role not in VALID_ROLES:
        raise ValueError("Role tidak valid.")

    def _create_in_fallback():
        store = _load_fallback_users_store()
        ukey = username.lower()
        if ukey in store:
            raise ValueError("Username sudah digunakan.")
        next_id = max([v["user_id"] for v in store.values()], default=0) + 1
        store[ukey] = {
            "user_id": next_id,
            "username": username,
            "password": password,
            "role": role,
            "password_hash": hash_password(password),
        }
        _save_fallback_users_store(store)
        return next_id

    if not _is_mysql_enabled():
        return _create_in_fallback()

    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO users
            (Username, Password_Hash, Role, Is_Active)
            VALUES (%s, %s, %s, 1)
            """,
            (
                username,
                hash_password(password),
                role,
            ),
        )
        connection.commit()
        return cursor.lastrowid
    except mysql.connector.IntegrityError as error:
        if connection is not None:
            connection.rollback()
        if error.errno == 1062:
            raise ValueError("Username sudah digunakan.")
        raise
    except Exception:
        if connection is not None:
            try:
                connection.rollback()
            except Exception:
                pass
        return _create_in_fallback()
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass


def get_all_users() -> pd.DataFrame:
    query = """
        SELECT
            User_ID,
            Username,
            Role
        FROM users
        WHERE Is_Active = 1
        ORDER BY User_ID
    """

    def _get_fallback_df():
        store = _load_fallback_users_store()
        rows = [
            {"User_ID": v["user_id"], "Username": v["username"], "Role": v["role"]}
            for v in sorted(store.values(), key=lambda x: x["user_id"])
        ]
        return pd.DataFrame(rows, columns=["User_ID", "Username", "Role"])

    if not _is_mysql_enabled():
        return _get_fallback_df()

    try:
        connection = get_connection()
        try:
            return pd.read_sql(query, connection)
        finally:
            connection.close()
    except Exception:
        return _get_fallback_df()


def delete_user(user_id, current_user_id):
    def _delete_in_fallback():
        if int(user_id) == int(current_user_id):
            return False, "Anda tidak dapat menghapus akun yang sedang digunakan."
        store = _load_fallback_users_store()
        target_key = None
        target_val = None
        for k, v in store.items():
            if int(v["user_id"]) == int(user_id):
                target_key = k
                target_val = v
                break
        if target_val is None:
            return False, "Akun tidak ditemukan."
        if target_val.get("role") == "Admin":
            admin_count = sum(1 for v in store.values() if v.get("role") == "Admin")
            if admin_count <= 1:
                return False, "Admin terakhir tidak dapat dihapus."
        del store[target_key]
        _save_fallback_users_store(store)
        return True, "Akun berhasil dihapus."

    if not _is_mysql_enabled():
        return _delete_in_fallback()

    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        if int(user_id) == int(current_user_id):
            return False, (
                "Anda tidak dapat menghapus akun "
                "yang sedang digunakan."
            )

        cursor.execute(
            """
            SELECT User_ID, Role
            FROM users
            WHERE User_ID = %s
            """,
            (user_id,),
        )
        user = cursor.fetchone()
        if user is None:
            return False, "Akun tidak ditemukan."

        if user["Role"] == "Admin":
            cursor.execute(
                """
                SELECT COUNT(*) AS total_admin
                FROM users
                WHERE Role = 'Admin'
                AND Is_Active = 1
                """
            )
            total_admin = cursor.fetchone()["total_admin"]
            if total_admin <= 1:
                return False, "Admin terakhir tidak dapat dihapus."

        cursor.execute(
            "DELETE FROM users WHERE User_ID = %s",
            (user_id,),
        )
        connection.commit()
        return True, "Akun berhasil dihapus."
    except Exception:
        if connection is not None:
            try:
                connection.rollback()
            except Exception:
                pass
        return _delete_in_fallback()
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass