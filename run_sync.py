import os
from pathlib import Path
import pymysql

RAILWAY = {
    "host": "hayabusa.proxy.rlwy.net",
    "port": 52272,
    "user": "root",
    "password": "pRYCxBDKotgJbiIeWGuxcrNcCQpmaRYj",
    "database": "railway",
    "autocommit": True,
    "connect_timeout": 15,
}

LOCAL_HOSTS = ["127.0.0.1", "localhost"]
LOCAL_SOCKETS = [
    "/Applications/XAMPP/xamppfiles/var/mysql/mysql.sock",
    "/tmp/mysql.sock",
    "/opt/homebrew/var/mysql/mysql.sock",
    "/usr/local/var/mysql/mysql.sock",
]


def connect_local():
    for h in LOCAL_HOSTS:
        for pwd in ["", "root", "123456", "password"]:
            try:
                return pymysql.connect(
                    host=h,
                    port=3306,
                    user="root",
                    password=pwd,
                    database="dhsd_tabnow",
                    connect_timeout=2,
                )
            except Exception:
                pass

    for sock in LOCAL_SOCKETS:
        if os.path.exists(sock):
            for pwd in ["", "root", "123456", "password"]:
                try:
                    return pymysql.connect(
                        unix_socket=sock,
                        user="root",
                        password=pwd,
                        database="dhsd_tabnow",
                        connect_timeout=2,
                    )
                except Exception:
                    pass
    return None


def sql_literal(val):
    if val is None:
        return "NULL"
    if isinstance(val, bool):
        return "1" if val else "0"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, (bytes, bytearray)):
        return "0x" + val.hex()
    s = str(val)
    s = s.replace("\\", "\\\\")
    s = s.replace("'", "\\'")
    s = s.replace("\r", "\\r")
    s = s.replace("\n", "\\n")
    return "'" + s + "'"


def dump_local(conn):
    parts = ["SET NAMES utf8mb4;", "SET FOREIGN_KEY_CHECKS = 0;"]
    with conn.cursor() as cur:
        cur.execute("SHOW TABLES;")
        tables = [r[0] for r in cur.fetchall()]
        print(f"[LOKAL] Tabel: {tables}", flush=True)
        for tbl in tables:
            cur.execute(f"SHOW CREATE TABLE {tbl};")
            parts.append(f"DROP TABLE IF EXISTS {tbl};")
            parts.append(cur.fetchone()[1] + ";")

            cur.execute(f"SELECT * FROM {tbl};")
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description]
            print(f"[LOKAL] {tbl}: {len(rows)} baris", flush=True)
            if rows:
                col_list = ", ".join(f"{c}" for c in cols)
                for i in range(0, len(rows), 200):
                    chunk = rows[i : i + 200]
                    row_sql = [
                        "(" + ", ".join(sql_literal(v) for v in row) + ")"
                        for row in chunk
                    ]
                    parts.append(
                        f"INSERT INTO {tbl} ({col_list}) VALUES\n"
                        + ",\n".join(row_sql)
                        + ";"
                    )
    parts.append("SET FOREIGN_KEY_CHECKS = 1;")
    return "\n\n".join(parts)


def load_files():
    db_dir = Path("database")
    preferred = [
        db_dir / "schema.sql",
        db_dir / "seed.sql",
        db_dir / "users.sql",
    ]
    files = [p for p in preferred if p.exists()]
    if not files:
        files = sorted(
            [p for p in db_dir.glob("*.sql") if p.name != "import_railway.sql"]
        )
    print(f"[FILE] Sumber: {[p.name for p in files]}", flush=True)
    parts = ["SET NAMES utf8mb4;", "SET FOREIGN_KEY_CHECKS = 0;"]
    for p in files:
        txt = p.read_text(encoding="utf-8", errors="ignore")
        lines = [
            ln
            for ln in txt.splitlines()
            if not ln.lstrip()
            .lower()
            .startswith(("use ", "create database", "drop database"))
        ]
        parts.append("\n".join(lines))
    parts.append("SET FOREIGN_KEY_CHECKS = 1;")
    return "\n\n".join(parts)


def split_sql(sql_text):
    stmts, buf = [], []
    ss = ds = bt = esc = False
    for ch in sql_text:
        if esc:
            buf.append(ch)
            esc = False
            continue
        if ch == "\\":
            buf.append(ch)
            esc = True
            continue
        if ch == "'" and not ds and not bt:
            ss = not ss
            buf.append(ch)
        elif ch == '"' and not ss and not bt:
            ds = not ds
            buf.append(ch)
        elif ch == "`" and not ss and not ds:
            bt = not bt
            buf.append(ch)
        elif ch == ";" and not ss and not ds and not bt:
            s = "".join(buf).strip()
            if s and not all(
                l.strip().startswith("--") or not l.strip() for l in s.splitlines()
            ):
                stmts.append(s)
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail and not all(
        l.strip().startswith("--") or not l.strip() for l in tail.splitlines()
    ):
        stmts.append(tail)
    return stmts


def main():
    print("[1/3] Cek MySQL lokal...", flush=True)
    loc = connect_local()
    if loc is not None:
        sql_dump = dump_local(loc)
        loc.close()
    else:
        print(
            "[INFO] MySQL lokal tidak aktif, pakai file SQL di database/.",
            flush=True,
        )
        sql_dump = load_files()

    out_path = Path("database/import_railway.sql")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(sql_dump, encoding="utf-8")

    stmts = split_sql(sql_dump)
    print(f"[2/3] Konek ke Railway ({RAILWAY['host']}:{RAILWAY['port']})...", flush=True)
    conn = pymysql.connect(**RAILWAY)
    print(f"[3/3] Eksekusi {len(stmts)} statement...", flush=True)
    with conn.cursor() as cur:
        for st in stmts:
            cur.execute(st)
        cur.execute("SHOW TABLES;")
        tbls = [r[0] for r in cur.fetchall()]
        print("Hasil akhir jumlah baris:", flush=True)
        for t in tbls:
            cur.execute(f"SELECT COUNT(*) FROM {t};")
            print(f"  - {t}: {cur.fetchone()[0]} baris", flush=True)
    conn.close()
    print("[SELESAI]", flush=True)


main()