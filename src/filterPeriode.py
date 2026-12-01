import pandas as pd
from pathlib import Path

# ========================================
# PATH FILE
# ========================================

INPUT_FILE = Path(
    "data/preprocessing/dataset_perbaikan_tanggal.xlsx"
)

OUTPUT_FILE = Path(
    "data/preprocessing/dataset_periode_2022_2024.xlsx"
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
print("FILTER PERIODE PENELITIAN")
print("=" * 60)

print(f"Jumlah data awal : {len(df)}")


# ========================================
# FILTER DATA VALID
# ========================================

tanggal_min = pd.Timestamp("2022-01-01")
tanggal_max = pd.Timestamp("2024-12-31")

mask_valid = (
    df["Tanggal Pembukaan"].notna()
    & (df["Tanggal Pembukaan"] >= tanggal_min)
    & (df["Tanggal Pembukaan"] <= tanggal_max)
)

df_final = df[mask_valid].copy()


# ========================================
# HASIL FILTER
# ========================================

jumlah_dihapus = len(df) - len(df_final)

print()
print("HASIL FILTER")
print("-" * 60)

print(f"Data awal              : {len(df)}")
print(f"Data valid 2022-2024   : {len(df_final)}")
print(f"Data dikeluarkan       : {jumlah_dihapus}")


# ========================================
# CEK CAMPAIGN
# ========================================

print()
print("Jumlah data berdasarkan campaign:")
print("-" * 60)

print(
    df_final["Kode Marketing"]
    .value_counts()
    .to_string()
)


# ========================================
# CEK PEMBUKAAN VIA
# ========================================

print()
print("Jumlah data berdasarkan Pembukaan Via:")
print("-" * 60)

print(
    df_final["Pembukaan Via"]
    .value_counts(dropna=False)
    .to_string()
)


# ========================================
# CEK TANGGAL
# ========================================

print()
print("Rentang tanggal:")
print("-" * 60)

print(
    f"Tanggal paling awal : "
    f"{df_final['Tanggal Pembukaan'].min()}"
)

print(
    f"Tanggal paling akhir : "
    f"{df_final['Tanggal Pembukaan'].max()}"
)


# ========================================
# SIMPAN DATASET FINAL
# ========================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df_final.to_excel(
    OUTPUT_FILE,
    index=False
)


print()
print("=" * 60)
print("FILTER PERIODE SELESAI")
print("=" * 60)

print("File disimpan di:")
print(OUTPUT_FILE)