import pandas as pd
from pathlib import Path


# ============================================================
# FILE
# ============================================================

INPUT_FILE = Path(
    "data/preprocessing/dataset_masking.xlsx"
)

OUTPUT_FILE = Path(
    "data/preprocessing/dataset_final.xlsx"
)


print("=" * 60)
print("FINALISASI DATASET")
print("=" * 60)


# ============================================================
# 1. BACA DATA
# ============================================================

print("\nMembaca dataset...")

df = pd.read_excel(
    INPUT_FILE,
    dtype="string",
    keep_default_na=True
)

print(f"Jumlah baris : {len(df)}")
print(f"Jumlah kolom : {len(df.columns)}")


# ============================================================
# 2. PERBAIKAN NIK
# ============================================================

print("\n" + "=" * 60)
print("PERBAIKAN NIK")
print("=" * 60)

# Pastikan NIK string
df["NIK"] = df["NIK"].astype("string")

# Hilangkan spasi
df["NIK"] = df["NIK"].str.strip()

# Semua bentuk kosong dijadikan NA
df.loc[
    df["NIK"].isna(),
    "NIK"
] = pd.NA

# Tangkap string kosong
df.loc[
    df["NIK"].eq(""),
    "NIK"
] = pd.NA

# Tangkap string yang hanya berisi spasi
df.loc[
    df["NIK"].str.fullmatch(r"\s*", na=False),
    "NIK"
] = pd.NA

# Tangkap berbagai tulisan yang berarti kosong
nilai_kosong = [
    "nan",
    "NaN",
    "NAN",
    "none",
    "None",
    "NONE",
    "null",
    "NULL",
    "Null",
    "n/a",
    "N/a",
    "N/A"
]

df.loc[
    df["NIK"].isin(nilai_kosong),
    "NIK"
] = pd.NA


# Hitung sebelum diisi
jumlah_nik_kosong = df["NIK"].isna().sum()

print(
    f"Jumlah NIK kosong yang ditemukan : "
    f"{jumlah_nik_kosong}"
)


# ============================================================
# ISI N/A
# ============================================================

df["NIK"] = df["NIK"].fillna("N/A")

print(
    f"Jumlah NIK yang diisi N/A : "
    f"{(df['NIK'] == 'N/A').sum()}"
)


# ============================================================
# 3. PERBAIKAN PEMBUKAAN VIA
# ============================================================

print("\n" + "=" * 60)
print("PERBAIKAN PEMBUKAAN VIA")
print("=" * 60)

df["Pembukaan Via"] = (
    df["Pembukaan Via"]
    .astype("string")
    .str.strip()
)

# Semua bentuk kosong
df.loc[
    df["Pembukaan Via"].isna(),
    "Pembukaan Via"
] = pd.NA

df.loc[
    df["Pembukaan Via"].eq(""),
    "Pembukaan Via"
] = pd.NA

df.loc[
    df["Pembukaan Via"].str.fullmatch(
        r"\s*",
        na=False
    ),
    "Pembukaan Via"
] = pd.NA

df.loc[
    df["Pembukaan Via"].isin(
        [
            "nan",
            "NaN",
            "None",
            "none",
            "NULL",
            "null"
        ]
    ),
    "Pembukaan Via"
] = pd.NA


jumlah_via_kosong = (
    df["Pembukaan Via"]
    .isna()
    .sum()
)

print(
    f"Jumlah Pembukaan Via kosong : "
    f"{jumlah_via_kosong}"
)


# Semua kosong menjadi Web
df["Pembukaan Via"] = (
    df["Pembukaan Via"]
    .fillna("Web")
)

print(
    f"Jumlah Pembukaan Via yang diisi Web : "
    f"{jumlah_via_kosong}"
)


# ============================================================
# 4. VALIDASI SEBELUM SIMPAN
# ============================================================

print("\n" + "=" * 60)
print("VALIDASI SEBELUM SIMPAN")
print("=" * 60)

print(
    "NIK kosong :",
    df["NIK"].isna().sum()
)

print(
    "NIK N/A :",
    (df["NIK"] == "N/A").sum()
)

print(
    "Pembukaan Via kosong :",
    df["Pembukaan Via"].isna().sum()
)

print("\nDistribusi Pembukaan Via:")

print(
    df["Pembukaan Via"]
    .value_counts()
)


# ============================================================
# 5. SIMPAN
# ============================================================

print("\n" + "=" * 60)
print("MENYIMPAN DATASET")
print("=" * 60)

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_excel(
    OUTPUT_FILE,
    index=False
)

print(
    "File berhasil disimpan:"
)

print(
    OUTPUT_FILE
)


# ============================================================
# 6. BACA ULANG FILE EXCEL
# ============================================================

print("\n" + "=" * 60)
print("VERIFIKASI FILE EXCEL")
print("=" * 60)

df_cek = pd.read_excel(
    OUTPUT_FILE,
    dtype="string",
    keep_default_na=False
)


# Cek NIK yang benar-benar kosong
nik_kosong_excel = (
    df_cek["NIK"]
    .isna()
    .sum()
)

nik_string_kosong_excel = (
    df_cek["NIK"]
    .astype("string")
    .str.strip()
    .eq("")
    .sum()
)

nik_na_excel = (
    df_cek["NIK"]
    .astype("string")
    .eq("N/A")
    .sum()
)


print(
    f"Jumlah NIK kosong setelah dibaca ulang : "
    f"{nik_kosong_excel}"
)

print(
    f"Jumlah NIK string kosong              : "
    f"{nik_string_kosong_excel}"
)

print(
    f"Jumlah NIK N/A                         : "
    f"{nik_na_excel}"
)


# Pembukaan Via
via_kosong_excel = (
    df_cek["Pembukaan Via"]
    .astype("string")
    .str.strip()
    .eq("")
    .sum()
)

print(
    f"Pembukaan Via kosong setelah dibaca ulang : "
    f"{via_kosong_excel}"
)


# ============================================================
# 7. TAMPILKAN CONTOH
# ============================================================

print("\n" + "=" * 60)
print("CONTOH DATA NIK")
print("=" * 60)

print(
    df_cek[
        ["Kode Marketing", "NIK", "Acc Number", "Pembukaan Via"]
    ]
    .head(15)
    .to_string(index=False)
)


# ============================================================
# 8. HASIL AKHIR
# ============================================================

print("\n" + "=" * 60)
print("FINALISASI SELESAI")
print("=" * 60)

print(
    f"Jumlah baris : {len(df_cek)}"
)

print(
    f"Jumlah kolom : {len(df_cek.columns)}"
)

print(
    f"NIK N/A : {nik_na_excel}"
)

print(
    f"NIK kosong : {nik_kosong_excel}"
)

print(
    f"Pembukaan Via kosong : {via_kosong_excel}"
)

print("\nFile final:")
print(OUTPUT_FILE)

print("=" * 60)