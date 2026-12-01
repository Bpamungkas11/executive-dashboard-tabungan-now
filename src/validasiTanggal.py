import pandas as pd
from pathlib import Path

# ========================================
# PATH FILE
# ========================================

INPUT_FILE = Path(
    "data/preprocessing/dataset_perbaikan_tanggal.xlsx"
)


# ========================================
# BACA DATA
# ========================================

df = pd.read_excel(INPUT_FILE)

df["Tanggal Pembukaan"] = pd.to_datetime(
    df["Tanggal Pembukaan"],
    errors="coerce"
)


print("=" * 60)
print("VALIDASI TANGGAL PEMBUKAAN")
print("=" * 60)

print(f"Jumlah baris : {len(df)}")


# ========================================
# 1. TANGGAL KOSONG
# ========================================

data_kosong = df[
    df["Tanggal Pembukaan"].isna()
].copy()

print()
print("=" * 60)
print("1. DATA DENGAN TANGGAL KOSONG")
print("=" * 60)

print(
    f"Jumlah tanggal kosong : "
    f"{len(data_kosong)}"
)


# ========================================
# 2. JUMLAH BERDASARKAN CAMPAIGN
# ========================================

print()
print("Jumlah tanggal kosong berdasarkan campaign:")
print("-" * 60)

kosong_campaign = (
    data_kosong["Kode Marketing"]
    .value_counts()
)

print(kosong_campaign.to_string())


# ========================================
# 3. JUMLAH BERDASARKAN PEMBUKAAN VIA
# ========================================

print()
print("Jumlah tanggal kosong berdasarkan Pembukaan Via:")
print("-" * 60)

kosong_via = (
    data_kosong["Pembukaan Via"]
    .fillna("KOSONG")
    .value_counts()
)

print(kosong_via.to_string())


# ========================================
# 4. CROSS CHECK CAMPAIGN + VIA
# ========================================

print()
print("=" * 60)
print("2. CAMPAIGN DAN PEMBUKAAN VIA")
print("=" * 60)

cross_check = pd.crosstab(
    data_kosong["Kode Marketing"],
    data_kosong["Pembukaan Via"]
)

print(cross_check.to_string())


# ========================================
# 5. CEK TANGGAL DI LUAR PERIODE
# ========================================

tanggal_min = pd.Timestamp("2022-01-01")
tanggal_max = pd.Timestamp("2024-12-31")

data_luar_periode = df[
    df["Tanggal Pembukaan"].notna()
    & (
        (df["Tanggal Pembukaan"] < tanggal_min)
        | (df["Tanggal Pembukaan"] > tanggal_max)
    )
].copy()

print()
print("=" * 60)
print("3. DATA DI LUAR PERIODE PENELITIAN")
print("=" * 60)

print(
    f"Jumlah data di luar periode 2022-2024 : "
    f"{len(data_luar_periode)}"
)

print()
print("Berdasarkan campaign:")
print(
    data_luar_periode[
        "Kode Marketing"
    ].value_counts().to_string()
)


# ========================================
# 6. CEK DATA VALID
# ========================================

data_valid = df[
    df["Tanggal Pembukaan"].notna()
    & (
        (df["Tanggal Pembukaan"] >= tanggal_min)
        & (df["Tanggal Pembukaan"] <= tanggal_max)
    )
].copy()

print()
print("=" * 60)
print("4. DATA VALID")
print("=" * 60)

print(
    f"Jumlah data valid 2022-2024 : "
    f"{len(data_valid)}"
)


# ========================================
# 7. REKAP AKHIR
# ========================================

print()
print("=" * 60)
print("REKAPITULASI")
print("=" * 60)

print(f"Total data              : {len(df)}")
print(f"Tanggal valid 2022-2024 : {len(data_valid)}")
print(f"Tanggal kosong          : {len(data_kosong)}")
print(f"Tanggal di luar periode : {len(data_luar_periode)}")

print()
print("=" * 60)
print("VALIDASI SELESAI")
print("=" * 60)