import pandas as pd
from pathlib import Path

INPUT_FILE = Path(
    "data/preprocessing/dataset_validasi_nik_acc.xlsx"
)

OUTPUT_FILE = Path(
    "data/preprocessing/dataset_masking.xlsx"
)


print("=" * 60)
print("MASKING NIK DAN ACC NUMBER")
print("=" * 60)


# ============================================================
# 1. MEMBACA DATA
# ============================================================

df = pd.read_excel(
    INPUT_FILE,
    dtype={
        "NIK": "string",
        "Acc Number": "string"
    }
)

print(f"Jumlah baris awal : {len(df)}")
print(f"Jumlah kolom      : {len(df.columns)}")


# ============================================================
# 2. MEMBERSIHKAN FORMAT ID
# ============================================================

def bersihkan_id(nilai):

    if pd.isna(nilai):
        return pd.NA

    nilai = str(nilai).strip()

    # Menghapus .0 jika merupakan hasil pembacaan
    # angka oleh Excel/pandas
    if nilai.endswith(".0"):
        nilai = nilai[:-2]

    return nilai


df["NIK"] = df["NIK"].apply(bersihkan_id)

df["Acc Number"] = (
    df["Acc Number"]
    .apply(bersihkan_id)
)


# ============================================================
# 3. FUNGSI MASKING
# ============================================================

def masking_id(nilai):

    if pd.isna(nilai):
        return pd.NA

    nilai = str(nilai).strip()

    if len(nilai) <= 5:
        return "*" * len(nilai)

    jumlah_mask = len(nilai) - 5

    return (
        "*" * jumlah_mask
        + nilai[-5:]
    )


# ============================================================
# 4. MASKING NIK
# ============================================================

print("\n" + "=" * 60)
print("MASKING NIK")
print("=" * 60)

jumlah_nik = df["NIK"].notna().sum()

df["NIK"] = df["NIK"].apply(masking_id)

print(
    f"Jumlah NIK yang dimasking : {jumlah_nik}"
)


# ============================================================
# 5. MASKING ACC NUMBER
# ============================================================

print("\n" + "=" * 60)
print("MASKING ACC NUMBER")
print("=" * 60)

jumlah_acc = df["Acc Number"].notna().sum()

df["Acc Number"] = (
    df["Acc Number"]
    .apply(masking_id)
)

print(
    f"Jumlah Acc Number yang dimasking : {jumlah_acc}"
)


# ============================================================
# 6. CONTOH HASIL
# ============================================================

print("\n" + "=" * 60)
print("CONTOH HASIL MASKING")
print("=" * 60)

print(
    df[
        ["NIK", "Acc Number"]
    ]
    .head(10)
    .to_string(index=False)
)


# ============================================================
# 7. SIMPAN DATA
# ============================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_excel(
    OUTPUT_FILE,
    index=False
)


print("\n" + "=" * 60)
print("MASKING SELESAI")
print("=" * 60)

print(f"Jumlah baris akhir : {len(df)}")
print(f"Jumlah kolom akhir : {len(df.columns)}")

print("\nFile disimpan di:")
print(OUTPUT_FILE)