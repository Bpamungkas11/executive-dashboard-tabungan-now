import hashlib
import hmac
import secrets
import os
from pathlib import Path

import mysql.connector
import pandas as pd
from dotenv import load_dotenv


# ==================================================
# KONFIGURASI DATABASE & DEPLOY FALLBACK
# ==================================================

PROJECT_ROOT = Path(_file_).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# Folder penyimpanan CSV cache & file CSV utama di folder database/
CSV_CACHE_DIR = PROJECT_ROOT / "data" / "cache"
MAIN_CSV_PATH = PROJECT_ROOT / "database" / "dhsd_tabnow.csv"


def _is_mysql_enabled():
    """Cek apakah koneksi MySQL diaktifkan (di Cloud set DISABLE_MYSQL=1 jika tanpa DB publik)."""
    if os.getenv("DISABLE_MYSQL", "").strip().lower() in ("1", "true", "yes"):
        return False
    return True


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        database=os.getenv("DB_NAME", "dhsd_tabnow"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        connection_timeout=3,
    )


def _load_csv_fallback(cache_csv_path: Path):
    """Baca CSV cache spesifik query jika ada; jika tidak ada, baca database/dhsd_tabnow.csv."""
    if cache_csv_path.exists():
        return pd.read_csv(cache_csv_path)
    if MAIN_CSV_PATH.exists():
        return pd.read_csv(MAIN_CSV_PATH)
    raise FileNotFoundError(
        f"Koneksi MySQL gagal dan file CSV tidak ditemukan di {cache_csv_path} maupun {MAIN_CSV_PATH}."
    )


# ==================================================
# LOAD DASHBOARD DATA - MYSQL & CSV FALLBACK
# ==================================================

def load_dashboard_data(
    query="SELECT * FROM fact_pembukaan;",
    params=None
):
    """
    Mengambil data dari MySQL dan menyimpannya ke CSV cache.
    Jika koneksi MySQL gagal (misal di Streamlit Cloud), otomatis fallback ke CSV.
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

def read_query(query, params=None):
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

def get_campaign_summary():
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

def get_channel_summary():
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

def get_monitoring_data():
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

def get_campaign_clustering_data():
    query = """
        SELECT
            c.Campaign_ID,
            c.Nama_Campaign,
            COUNT(f.Opening_ID) AS Total_Opening,

            COUNT(f.Opening_ID) /
            NULLIF(
                COUNT(DISTINCT DATE_FORMAT(d.Tanggal, '%Y-%m')),
                0
            ) AS Average_Opening_per_Month,

            (
                SUM(
                    CASE
                        WHEN m.Nama_Media = 'Livin'
                        THEN 1
                        ELSE 0
                    END
                ) / COUNT(f.Opening_ID)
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

# Akun fallback saat MySQL tidak tersedia di Streamlit Cloud
FALLBACK_USERS = {
    "bintang": {"user_id": 1, "username": "bintang", "password": "adminpertama", "role": "Admin"},
    "yogi": {"user_id": 2, "username": "yogi", "password": "managerpertama", "role": "Manager"},
    "tomy": {"user_id": 3, "username": "tomy", "password": "staffpertama", "role": "Staff"},
}


def hash_password(password):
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


def verify_password(password, stored_hash):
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


def count_users():
    if not _is_mysql_enabled():
        return len(FALLBACK_USERS)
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
        return len(FALLBACK_USERS)


def authenticate_user(username, password):
    user_key = (username or "").strip().lower()

    if not _is_mysql_enabled():
        u = FALLBACK_USERS.get(user_key)
        if u and u["password"] == password:
            return {"user_id": u["user_id"], "username": u["username"], "role": u["role"]}
        return None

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
                # Jika tidak ketemu di DB, coba cek ke fallback
                u = FALLBACK_USERS.get(user_key)
                if u and u["password"] == password:
                    return {"user_id": u["user_id"], "username": u["username"], "role": u["role"]}
                return None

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
        # Konek MySQL gagal di Cloud, gunakan akun fallback
        u = FALLBACK_USERS.get(user_key)
        if u and u["password"] == password:
            return {"user_id": u["user_id"], "username": u["username"], "role": u["role"]}
        return None


def create_user(username, password, role):
    username = username.strip()
    if not username:
        raise ValueError("Username wajib diisi.")
    if len(username) > 100:
        raise ValueError("Username maksimal 100 karakter.")
    if len(password) < 8:
        raise ValueError("Password minimal 8 karakter.")
    if role not in VALID_ROLES:
        raise ValueError("Role tidak valid.")

    connection = get_connection()
    cursor = None
    try:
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
        connection.rollback()
        if error.errno == 1062:
            raise ValueError("Username sudah digunakan.")
        raise
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


def get_all_users():
    query = """
        SELECT
            User_ID,
            Username,
            Role
        FROM users
        WHERE Is_Active = 1
        ORDER BY User_ID
    """
    return read_query(query)


def delete_user(user_id, current_user_id):
    connection = get_connection()
    cursor = None
    try:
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
        connection.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()