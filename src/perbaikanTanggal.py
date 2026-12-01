import pandas as pd
from pathlib import Path

# =========================
# PATH FILE
# =========================

INPUT_FILE = Path(
    "data/preprocessing/dataset_cleaning.xlsx"
)

OUTPUT_FILE = Path(
    "data/preprocessing/dataset_perbaikan_tanggal.xlsx"
)


# =========================
# BACA DATA
# =========================

df = pd.read_excel(INPUT_FILE)

print("========================================")
print("PERBAIKAN TANGGAL PEMBUKAAN")
print("========================================")

print(f"Jumlah baris awal : {len(df)}")


# =========================
# KONVERSI TANGGAL
# =========================

df["Tanggal Pembukaan"] = pd.to_datetime(
    df["Tanggal Pembukaan"],
    errors="coerce"
)


# =========================
# IDENTIFIKASI TANGGAL 1970
# =========================

mask_1970 = (
    df["Tanggal Pembukaan"].notna()
    & (df["Tanggal Pembukaan"].dt.year == 1970)
)

jumlah_1970 = mask_1970.sum()

print(f"Jumlah tanggal 1970 : {jumlah_1970}")


# =========================
# FUNGSI PERBAIKAN
# =========================

def perbaiki_tanggal_1970(tanggal):

    if pd.isna(tanggal):
        return pd.NaT

    if tanggal.year == 1970:

        # Ambil nilai nanosecond sejak epoch.
        # Contoh:
        # 1970-01-01 00:00:00.020241011
        # menjadi 20241011

        nilai = tanggal.value

        teks = str(nilai)

        # Pastikan hanya mengambil 8 digit
        if len(teks) == 8:

            try:
                return pd.to_datetime(
                    teks,
                    format="%Y%m%d"
                )

            except ValueError:
                return pd.NaT

        return pd.NaT

    return tanggal


# =========================
# PERBAIKI TANGGAL
# =========================

df["Tanggal Pembukaan"] = df[
    "Tanggal Pembukaan"
].apply(perbaiki_tanggal_1970)


# =========================
# CEK HASIL PERBAIKAN
# =========================

jumlah_1970_setelah = (
    df["Tanggal Pembukaan"].notna()
    & (df["Tanggal Pembukaan"].dt.year == 1970)
).sum()


jumlah_missing = df[
    "Tanggal Pembukaan"
].isna().sum()


# =========================
# CEK PERIODE PENELITIAN
# =========================

tanggal_min = pd.Timestamp("2022-01-01")
tanggal_max = pd.Timestamp("2024-12-31")

mask_luar_periode = (
    df["Tanggal Pembukaan"].notna()
    & (
        (df["Tanggal Pembukaan"] < tanggal_min)
        | (df["Tanggal Pembukaan"] > tanggal_max)
    )
)

jumlah_luar_periode = mask_luar_periode.sum()


# =========================
# HASIL
# =========================

print()
print("HASIL PERBAIKAN")
print("----------------------------------------")

print(
    f"Jumlah tanggal 1970 sebelum : "
    f"{jumlah_1970}"
)

print(
    f"Jumlah tanggal 1970 setelah : "
    f"{jumlah_1970_setelah}"
)

print(
    f"Jumlah tanggal kosong       : "
    f"{jumlah_missing}"
)

print(
    f"Jumlah tanggal di luar "
    f"periode 2022-2024 : "
    f"{jumlah_luar_periode}"
)

print(
    f"Tanggal paling awal : "
    f"{df['Tanggal Pembukaan'].min()}"
)

print(
    f"Tanggal paling akhir : "
    f"{df['Tanggal Pembukaan'].max()}"
)


# =========================
# SIMPAN
# =========================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_excel(
    OUTPUT_FILE,
    index=False
)

print()
print("========================================")
print("FILE BERHASIL DISIMPAN")
print("========================================")
print(OUTPUT_FILE)