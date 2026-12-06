cat << 'EOF' > cek_db.py
import pymysql

conn = pymysql.connect(
    host="hayabusa.proxy.rlwy.net",
    port=52272,
    user="root",
    password="pRYCxBDKotgJbiIeWGuxcrNcCQpmaRYj",
    database="railway",
)

with conn.cursor() as cur:
    cur.execute("SHOW TABLES;")
    tables = [r[0] for r in cur.fetchall()]
    print("Tabel:", tables)
    for tbl in tables:
        cur.execute(f"SELECT COUNT(*) FROM ⁠ {tbl} ⁠;")
        print(f"  {tbl}: {cur.fetchone()[0]} baris")

conn.close()
EOF