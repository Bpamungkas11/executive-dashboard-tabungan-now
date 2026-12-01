import pandas as pd
from pathlib import Path

# ============================================================
# KONFIGURASI
# ============================================================

INPUT_FILE = Path(
    "data/preprocessing/dataset_periode_2022_2024.xlsx"
)

OUTPUT_FILE = Path(
    "data/preprocessing/dataset_validasi_nik_acc.xlsx"
)


# ============================================================
# MEMBACA DATASET
# ============================================================

print("=" * 60)
print("VALIDASI NIK DAN ACC NUMBER")
print("=" * 60)

df = pd.read_excel(INPUT_FILE)

print(f"Jumlah baris : {len(df)}")
print(f"Jumlah kolom : {len(df.columns)}")


# ============================================================
# PEMBERSIHAN NIK DAN ACC NUMBER
# ============================================================

print("\n" + "=" * 60)
print("PEMBERSIHAN NIK DAN ACC NUMBER")
print("=" * 60)

df["NIK"] = (
    df["NIK"]
    .astype("string")
    .str.strip()
    .replace(["", "nan", "None", "NaN"], pd.NA)
)

df["Acc Number"] = (
    df["Acc Number"]
    .astype("string")
    .str.strip()
    .replace(["", "nan", "None", "NaN"], pd.NA)
)


# ============================================================
# 1. VALIDASI NIK
# ============================================================

print("\n" + "=" * 60)
print("1. VALIDASI NIK")
print("=" * 60)

nik_terisi = df["NIK"].notna().sum()
nik_unik = df["NIK"].nunique(dropna=True)

# NIK yang muncul lebih dari satu kali
nik_count = (
    df["NIK"]
    .dropna()
    .value_counts()
)

nik_duplikat = nik_count[
    nik_count > 1
]

print(f"Jumlah NIK terisi : {nik_terisi}")
print(f"Jumlah NIK unik   : {nik_unik}")
print(f"Jumlah NIK duplikat : {len(nik_duplikat)}")
print(
    f"Jumlah baris yang memiliki NIK duplikat : "
    f"{nik_duplikat.sum()}"
)


# ============================================================
# 2. VALIDASI ACC NUMBER
# ============================================================

print("\n" + "=" * 60)
print("2. VALIDASI ACC NUMBER")
print("=" * 60)

acc_terisi = df["Acc Number"].notna().sum()
acc_unik = df["Acc Number"].nunique(dropna=True)

acc_count = (
    df["Acc Number"]
    .dropna()
    .value_counts()
)

acc_duplikat = acc_count[
    acc_count > 1
]

print(f"Jumlah Acc Number terisi : {acc_terisi}")
print(f"Jumlah Acc Number unik   : {acc_unik}")
print(f"Jumlah Acc Number duplikat : {len(acc_duplikat)}")
print(
    f"Jumlah baris yang memiliki Acc Number duplikat : "
    f"{acc_duplikat.sum()}"
)


# ============================================================
# 3. VALIDASI KOMBINASI NIK + ACC NUMBER
# ============================================================

print("\n" + "=" * 60)
print("3. VALIDASI KOMBINASI NIK + ACC NUMBER")
print("=" * 60)

df_nik_acc = df.dropna(
    subset=["NIK", "Acc Number"]
).copy()

kombinasi_count = (
    df_nik_acc
    .groupby(
        ["NIK", "Acc Number"]
    )
    .size()
)

kombinasi_duplikat = kombinasi_count[
    kombinasi_count > 1
]

jumlah_kombinasi_unik = len(kombinasi_count)

print(
    f"Jumlah kombinasi NIK + Acc Number unik : "
    f"{jumlah_kombinasi_unik}"
)

print(
    f"Jumlah kombinasi NIK + Acc Number duplikat : "
    f"{len(kombinasi_duplikat)}"
)

print(
    f"Jumlah baris yang termasuk kombinasi duplikat : "
    f"{kombinasi_duplikat.sum()}"
)


# ============================================================
# 4. NIK DENGAN BEBERAPA ACC NUMBER
# ============================================================

print("\n" + "=" * 60)
print("4. NIK DENGAN BEBERAPA ACC NUMBER")
print("=" * 60)

nik_multi_acc = (
    df_nik_acc
    .groupby("NIK")["Acc Number"]
    .nunique()
)

nik_multi_acc = nik_multi_acc[
    nik_multi_acc > 1
]

print(
    f"Jumlah NIK yang memiliki lebih dari satu "
    f"Acc Number : {len(nik_multi_acc)}"
)


# ============================================================
# 5. ACC NUMBER DENGAN BEBERAPA NIK
# ============================================================

print("\n" + "=" * 60)
print("5. ACC NUMBER DENGAN BEBERAPA NIK")
print("=" * 60)

acc_multi_nik = (
    df_nik_acc
    .groupby("Acc Number")["NIK"]
    .nunique()
)

acc_multi_nik = acc_multi_nik[
    acc_multi_nik > 1
]

print(
    f"Jumlah Acc Number yang memiliki lebih dari satu "
    f"NIK : {len(acc_multi_nik)}"
)


# ============================================================
# 6. ACC NUMBER MUNCUL PADA BEBERAPA CAMPAIGN
# ============================================================

print("\n" + "=" * 60)
print("6. ACC NUMBER PADA BEBERAPA CAMPAIGN")
print("=" * 60)

acc_campaign = (
    df.dropna(subset=["Acc Number"])
    .groupby("Acc Number")["Kode Marketing"]
    .nunique()
)

acc_campaign_multi = acc_campaign[
    acc_campaign > 1
]

print(
    f"Jumlah Acc Number yang muncul pada lebih dari satu "
    f"campaign : {len(acc_campaign_multi)}"
)


# ============================================================
# 7. NIK MUNCUL PADA BEBERAPA CAMPAIGN
# ============================================================

print("\n" + "=" * 60)
print("7. NIK PADA BEBERAPA CAMPAIGN")
print("=" * 60)

nik_campaign = (
    df.dropna(subset=["NIK"])
    .groupby("NIK")["Kode Marketing"]
    .nunique()
)

nik_campaign_multi = nik_campaign[
    nik_campaign > 1
]

print(
    f"Jumlah NIK yang muncul pada lebih dari satu "
    f"campaign : {len(nik_campaign_multi)}"
)


# ============================================================
# 8. DUPLIKASI RECORD PENELITIAN
# ============================================================

print("\n" + "=" * 60)
print("8. DUPLIKASI RECORD PENELITIAN")
print("=" * 60)

kolom_record = [
    "Kode Marketing",
    "Tanggal Pembukaan",
    "Pembukaan Via"
]

duplikat_record = df.duplicated(
    subset=kolom_record,
    keep=False
)

print(
    f"Jumlah baris dengan kombinasi "
    f"Campaign + Tanggal + Pembukaan Via duplikat : "
    f"{duplikat_record.sum()}"
)


# ============================================================
# 9. SIMPAN DATASET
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
# SELESAI
# ============================================================

print("\n" + "=" * 60)
print("VALIDASI SELESAI")
print("=" * 60)

print(f"File disimpan di:")
print(OUTPUT_FILE)