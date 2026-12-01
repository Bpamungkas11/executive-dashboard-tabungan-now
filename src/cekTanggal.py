import pandas as pd
from pathlib import Path


# ============================================================
# KONFIGURASI
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "preprocessing"
    / "dataset_cleaning.xlsx"
)


# ============================================================
# MEMBACA DATA
# ============================================================

print("=" * 60)
print("PEMERIKSAAN TANGGAL PEMBUKAAN")
print("=" * 60)

df = pd.read_excel(INPUT_FILE)


# Pastikan kolom tanggal menjadi datetime
df["Tanggal Pembukaan"] = pd.to_datetime(
    df["Tanggal Pembukaan"],
    errors="coerce"
)


# ============================================================
# MENAMPILKAN TANGGAL YANG TIDAK VALID
# ============================================================

tanggal_min = pd.Timestamp("2022-01-01")
tanggal_max = pd.Timestamp("2024-12-31")


data_invalid = df[
    (df["Tanggal Pembukaan"].isna())
    |
    (df["Tanggal Pembukaan"] < tanggal_min)
    |
    (df["Tanggal Pembukaan"] > tanggal_max)
].copy()


print(f"\nJumlah data bermasalah : {len(data_invalid)}")


# ============================================================
# MENAMPILKAN DATA
# ============================================================

if len(data_invalid) > 0:

    print("\nData yang perlu diperiksa:")
    print("-" * 60)

    kolom_tampil = [
        "Kode Marketing",
        "NIK",
        "Acc Number",
        "Tanggal Pembukaan",
        "Pembukaan Via"
    ]

    print(
        data_invalid[kolom_tampil]
        .to_string(index=False)
    )

else:

    print("\nTidak ditemukan tanggal yang bermasalah.")


# ============================================================
# RINGKASAN
# ============================================================

print("\n" + "=" * 60)
print("PEMERIKSAAN SELESAI")
print("=" * 60)