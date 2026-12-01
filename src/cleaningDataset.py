import pandas as pd
from pathlib import Path


# ============================================================
# KONFIGURASI FILE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "preprocessing" / "dataset_gabungan.xlsx"
OUTPUT_FILE = BASE_DIR / "data" / "preprocessing" / "dataset_cleaning.xlsx"


# ============================================================
# 1. MEMBACA DATASET
# ============================================================

print("=" * 60)
print("TAHAP CLEANING DATASET")
print("=" * 60)

print("\nMembaca dataset...")

df = pd.read_excel(INPUT_FILE)

print(f"Jumlah baris awal   : {len(df)}")
print(f"Jumlah kolom awal   : {len(df.columns)}")


# ============================================================
# 2. MEMBERSIHKAN NAMA KOLOM
# ============================================================

print("\n[1] Membersihkan nama kolom...")

df.columns = (
    df.columns
    .astype(str)
    .str.strip()
)


# ============================================================
# 3. MENGHAPUS KOLOM YANG 100% KOSONG
# ============================================================

print("\n[2] Mengecek kolom kosong...")

kolom_sebelum = len(df.columns)

kolom_kosong = [
    kolom
    for kolom in df.columns
    if df[kolom].isna().all()
]

if kolom_kosong:
    print(f"Kolom yang dihapus ({len(kolom_kosong)}):")

    for kolom in kolom_kosong:
        print(f"- {kolom}")

    df = df.drop(columns=kolom_kosong)

else:
    print("Tidak ada kolom yang 100% kosong.")


print(f"Jumlah kolom setelah cleaning : {len(df.columns)}")


# ============================================================
# 4. MEMASTIKAN 5 ATRIBUT PENELITIAN TERSEDIA
# ============================================================

print("\n[3] Mengecek atribut penelitian...")

kolom_penelitian = [
    "Kode Marketing",
    "NIK",
    "Acc Number",
    "Tanggal Pembukaan",
    "Pembukaan Via"
]

for kolom in kolom_penelitian:

    if kolom in df.columns:
        print(f"✓ {kolom}")
    else:
        print(f"✗ {kolom} TIDAK DITEMUKAN")


# ============================================================
# 5. MEMBERSIHKAN KODE MARKETING
# ============================================================

print("\n[4] Standardisasi Kode Marketing...")

df["Kode Marketing"] = (
    df["Kode Marketing"]
    .astype("string")
    .str.strip()
)


# Standardisasi campaign yang memiliki perbedaan
# huruf besar/kecil

mapping_campaign = {
    "mtd2024": "MTD2024",
    "Mtd2024": "MTD2024",
    "MTD2024": "MTD2024",

    "magenta": "MAGENTA",
    "MAGENTA": "MAGENTA"
}

df["Kode Marketing"] = (
    df["Kode Marketing"]
    .replace(mapping_campaign)
)


# ============================================================
# 6. MEMBERSIHKAN PEMBUKAAN VIA
# ============================================================

print("\n[5] Standardisasi Pembukaan Via...")

df["Pembukaan Via"] = (
    df["Pembukaan Via"]
    .astype("string")
    .str.strip()
)

# Menyamakan penulisan
df["Pembukaan Via"] = (
    df["Pembukaan Via"]
    .replace({
        "livin": "Livin",
        "LIVIN": "Livin",
        "web": "Web",
        "WEB": "Web"
    })
)


# ============================================================
# 7. MEMBERSIHKAN TANGGAL PEMBUKAAN
# ============================================================

print("\n[6] Membersihkan Tanggal Pembukaan...")

df["Tanggal Pembukaan"] = pd.to_datetime(
    df["Tanggal Pembukaan"],
    errors="coerce"
)

jumlah_tanggal_invalid = df["Tanggal Pembukaan"].isna().sum()

print(
    f"Jumlah tanggal yang tidak dapat dibaca: "
    f"{jumlah_tanggal_invalid}"
)


# ============================================================
# 8. MEMBERSIHKAN NIK DAN ACC NUMBER
# ============================================================

print("\n[7] Membersihkan NIK dan Acc Number...")

df["NIK"] = (
    df["NIK"]
    .astype("string")
    .str.strip()
)

df["Acc Number"] = (
    df["Acc Number"]
    .astype("string")
    .str.strip()
)


# ============================================================
# 9. MENGHAPUS BARIS YANG TIDAK MEMILIKI CAMPAIGN
# ============================================================

print("\n[8] Mengecek Kode Marketing kosong...")

jumlah_campaign_kosong = df["Kode Marketing"].isna().sum()

print(
    f"Jumlah baris tanpa Kode Marketing: "
    f"{jumlah_campaign_kosong}"
)

if jumlah_campaign_kosong > 0:

    df = df.dropna(
        subset=["Kode Marketing"]
    )


# ============================================================
# 10. MENYIMPAN DATASET CLEANING
# ============================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_excel(
    OUTPUT_FILE,
    index=False
)


# ============================================================
# 11. RINGKASAN HASIL
# ============================================================

print("\n" + "=" * 60)
print("HASIL CLEANING DATASET")
print("=" * 60)

print(f"Jumlah baris awal       : {len(pd.read_excel(INPUT_FILE))}")
print(f"Jumlah baris akhir      : {len(df)}")
print(f"Jumlah kolom awal       : {kolom_sebelum}")
print(f"Jumlah kolom akhir      : {len(df.columns)}")

print("\nCampaign setelah standardisasi:")

print(
    df["Kode Marketing"]
    .value_counts()
    .to_string()
)

print("\nPembukaan Via:")

print(
    df["Pembukaan Via"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nDataset cleaning berhasil disimpan di:")

print(OUTPUT_FILE)

print("\n" + "=" * 60)