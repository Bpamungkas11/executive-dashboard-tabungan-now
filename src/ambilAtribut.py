import pandas as pd
from pathlib import Path


# ============================================================
# KONFIGURASI FILE
# ============================================================

INPUT_FILE = Path(
    "data/preprocessing/dataset_final.xlsx"
)

OUTPUT_FILE = Path(
    "data/preprocessing/dataset_penelitian.xlsx"
)


# ============================================================
# ATRIBUT YANG DIGUNAKAN DALAM PENELITIAN
# ============================================================

ATRIBUT_PENELITIAN = [
    "Kode Marketing",
    "NIK",
    "Acc Number",
    "Tanggal Pembukaan",
    "Pembukaan Via"
]


# ============================================================
# HEADER
# ============================================================

print("=" * 60)
print("PENGAMBILAN ATRIBUT PENELITIAN")
print("=" * 60)


# ============================================================
# 1. MEMBACA DATASET FINAL
# ============================================================

print("\nMembaca dataset final...")

df = pd.read_excel(
    INPUT_FILE,
    dtype="string"
)

print(
    f"Jumlah baris awal : {len(df)}"
)

print(
    f"Jumlah kolom awal : {len(df.columns)}"
)


# ============================================================
# 2. PEMERIKSAAN ATRIBUT
# ============================================================

print("\n" + "=" * 60)
print("PEMERIKSAAN ATRIBUT")
print("=" * 60)

semua_tersedia = True

for atribut in ATRIBUT_PENELITIAN:

    if atribut in df.columns:

        print(
            f"✓ {atribut}"
        )

    else:

        print(
            f"✗ {atribut} TIDAK DITEMUKAN"
        )

        semua_tersedia = False


if not semua_tersedia:

    raise ValueError(
        "Terdapat atribut penelitian yang tidak ditemukan."
    )


# ============================================================
# 3. MENGAMBIL ATRIBUT
# ============================================================

print("\n" + "=" * 60)
print("MENGAMBIL ATRIBUT PENELITIAN")
print("=" * 60)


df_atribut = df[
    ATRIBUT_PENELITIAN
].copy()


print(
    f"Jumlah baris setelah pengambilan : "
    f"{len(df_atribut)}"
)

print(
    f"Jumlah kolom setelah pengambilan : "
    f"{len(df_atribut.columns)}"
)


# ============================================================
# 4. MEMASTIKAN FORMAT TANGGAL
# ============================================================

print("\n" + "=" * 60)
print("PEMERIKSAAN TANGGAL")
print("=" * 60)


df_atribut["Tanggal Pembukaan"] = pd.to_datetime(
    df_atribut["Tanggal Pembukaan"],
    errors="coerce"
)


jumlah_tanggal_kosong = (
    df_atribut["Tanggal Pembukaan"]
    .isna()
    .sum()
)


print(
    f"Jumlah tanggal kosong : "
    f"{jumlah_tanggal_kosong}"
)


if jumlah_tanggal_kosong == 0:

    print(
        "✓ Seluruh tanggal pembukaan tersedia."
    )

else:

    print(
        "⚠ Masih terdapat tanggal kosong."
    )


# ============================================================
# 5. PEMERIKSAAN PEMBUKAAN VIA
# ============================================================

print("\n" + "=" * 60)
print("PEMERIKSAAN PEMBUKAAN VIA")
print("=" * 60)


df_atribut["Pembukaan Via"] = (
    df_atribut["Pembukaan Via"]
    .astype("string")
    .str.strip()
)


# Jika masih terdapat kosong,
# isi dengan Web sesuai keputusan preprocessing
jumlah_via_kosong = (
    df_atribut["Pembukaan Via"]
    .isna()
    .sum()
)


if jumlah_via_kosong > 0:

    print(
        f"Pembukaan Via kosong ditemukan : "
        f"{jumlah_via_kosong}"
    )

    df_atribut["Pembukaan Via"] = (
        df_atribut["Pembukaan Via"]
        .fillna("Web")
    )

    print(
        "✓ Seluruh Pembukaan Via kosong "
        "diisi dengan Web."
    )

else:

    print(
        "✓ Tidak ada Pembukaan Via kosong."
    )


print("\nDistribusi Pembukaan Via:")

print(
    df_atribut["Pembukaan Via"]
    .value_counts()
)


# ============================================================
# 6. PEMERIKSAAN NIK
# ============================================================

print("\n" + "=" * 60)
print("PEMERIKSAAN NIK")
print("=" * 60)


df_atribut["NIK"] = (
    df_atribut["NIK"]
    .astype("string")
    .str.strip()
)


# Pastikan nilai kosong menjadi N/A
df_atribut["NIK"] = df_atribut["NIK"].replace(
    [
        "",
        " ",
        "nan",
        "NaN",
        "NAN",
        "None",
        "none",
        "NULL",
        "null"
    ],
    pd.NA
)


df_atribut["NIK"] = (
    df_atribut["NIK"]
    .fillna("N/A")
)


jumlah_nik_na = (
    df_atribut["NIK"] == "N/A"
).sum()


print(
    f"Jumlah NIK N/A : "
    f"{jumlah_nik_na}"
)


# ============================================================
# 7. PEMERIKSAAN ACC NUMBER
# ============================================================

print("\n" + "=" * 60)
print("PEMERIKSAAN ACC NUMBER")
print("=" * 60)


df_atribut["Acc Number"] = (
    df_atribut["Acc Number"]
    .astype("string")
    .str.strip()
)


jumlah_acc_kosong = (
    df_atribut["Acc Number"]
    .isna()
    .sum()
)


print(
    f"Jumlah Acc Number kosong : "
    f"{jumlah_acc_kosong}"
)


# ============================================================
# 8. URUTAN KOLOM
# ============================================================

df_atribut = df_atribut[
    [
        "Kode Marketing",
        "NIK",
        "Acc Number",
        "Tanggal Pembukaan",
        "Pembukaan Via"
    ]
]


# ============================================================
# 9. VALIDASI DATASET
# ============================================================

print("\n" + "=" * 60)
print("VALIDASI DATASET HASIL")
print("=" * 60)


print(
    f"Jumlah baris : "
    f"{len(df_atribut)}"
)

print(
    f"Jumlah kolom : "
    f"{len(df_atribut.columns)}"
)


print("\nDaftar atribut:")

for nomor, kolom in enumerate(
    df_atribut.columns,
    start=1
):

    print(
        f"{nomor}. {kolom}"
    )


# ============================================================
# 10. VALIDASI KOSONG
# ============================================================

print("\nJumlah data kosong setiap atribut:")

for kolom in df_atribut.columns:

    jumlah_kosong = (
        df_atribut[kolom]
        .isna()
        .sum()
    )

    print(
        f"{kolom:<25} : "
        f"{jumlah_kosong}"
    )


# ============================================================
# 11. SIMPAN DATASET
# ============================================================

print("\n" + "=" * 60)
print("MENYIMPAN DATASET")
print("=" * 60)


OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)


df_atribut.to_excel(
    OUTPUT_FILE,
    index=False
)


# ============================================================
# 12. HASIL AKHIR
# ============================================================

print("\n" + "=" * 60)
print("PENGAMBILAN ATRIBUT SELESAI")
print("=" * 60)


print(
    f"Jumlah baris akhir : "
    f"{len(df_atribut)}"
)

print(
    f"Jumlah kolom akhir : "
    f"{len(df_atribut.columns)}"
)


print("\nAtribut yang digunakan:")

for nomor, kolom in enumerate(
    df_atribut.columns,
    start=1
):

    print(
        f"{nomor}. {kolom}"
    )


print("\nFile disimpan di:")

print(
    OUTPUT_FILE
)

print("\n" + "=" * 60)
print("DATASET ATRIBUT PENELITIAN SIAP")
print("=" * 60)