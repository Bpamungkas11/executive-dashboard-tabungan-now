import hashlib
import hmac
import secrets
import os
from pathlib import Path
import mysql.connector
import pandas as pd
from dotenv import load_dotenv

# KONFIGURASI DATABASE
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD", ""),
    )


def read_query(query, params=None):
    connection = get_connection()

    try:
        return pd.read_sql(query, connection, params=params)
    finally:
        connection.close()

# FILTER OPTIONS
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

# CAMPAIGN SUMMARY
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

# CHANNEL SUMMARY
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

# MONITORING DATA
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

# CLUSTERING DATA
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

# AUTENTIKASI DAN PENGELOLAAN AKUN
PASSWORD_ITERATIONS = 310_000

VALID_ROLES = ("Admin", "Manager", "Staff")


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

        return hmac.compare_digest(digest.hex(), digest_hex)

    except (ValueError, TypeError, AttributeError):
        return False


def count_users():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")

        return int(cursor.fetchone()[0])

    finally:
        cursor.close()
        connection.close()


def authenticate_user(username, password):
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

    try:
        cursor = connection.cursor(dictionary=True)

        # Mencegah Admin menghapus akun sendiri
        if int(user_id) == int(current_user_id):
            return False, "Anda tidak dapat menghapus akun yang sedang digunakan."

        # Ambil informasi akun yang akan dihapus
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

        # Mencegah penghapusan Admin terakhir
        if user["Role"] == "Admin":
            cursor.execute(
                """
                SELECT COUNT(*) AS total_admin
                FROM users
                WHERE Role = 'Admin' AND Is_Active = 1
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
        connection.close()