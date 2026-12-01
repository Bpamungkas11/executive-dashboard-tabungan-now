import pandas as pd
from pathlib import Path


# ============================================================
# 1. KONFIGURASI PROJECT
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

FILE_EXCEL = (
    BASE_DIR
    / "data"
    / "raw"
    / "Report Aktivasi OOB_20241227.xlsx"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "preprocessing"
    / "dataset_gabungan.xlsx"
)


# ============================================================
# 2. MEMBACA FILE EXCEL
# ============================================================

excel = pd.ExcelFile(FILE_EXCEL)

print("\n" + "=" * 60)
print("PROSES PENGGABUNGAN DATA")
print("=" * 60)

print(f"Total sheet ditemukan : {len(excel.sheet_names)}")


# ============================================================
# 3. MENYIAPKAN TEMPAT PENYIMPANAN DATA
# ============================================================

data_gabungan = []


# ============================================================
# 4. MEMPROSES SETIAP SHEET
# ============================================================

for sheet in excel.sheet_names:

    print(f"\nMemproses sheet : {sheet}")

    # --------------------------------------------------------
    # Membaca seluruh sheet tanpa menentukan header
    # --------------------------------------------------------

    df_raw = pd.read_excel(
        FILE_EXCEL,
        sheet_name=sheet,
        header=None,
        dtype=object
    )

    # --------------------------------------------------------
    # Mencari baris header berdasarkan "Kode Marketing"
    # --------------------------------------------------------

    header_row = None

    for i in range(len(df_raw)):

        row = (
            df_raw.iloc[i]
            .astype(str)
            .str.strip()
        )

        if row.eq("Kode Marketing").any():
            header_row = i
            break

    # --------------------------------------------------------
    # Jika header tidak ditemukan
    # --------------------------------------------------------

    if header_row is None:

        print("  ⚠ Header 'Kode Marketing' tidak ditemukan.")
        print("  → Sheet dilewati.")

        continue

    print(f"  Header ditemukan pada baris : {header_row + 1}")

    # --------------------------------------------------------
    # Mengambil data setelah baris header
    # --------------------------------------------------------

    df = df_raw.iloc[header_row + 1:].copy()

    # Menggunakan baris header sebagai nama kolom
    df.columns = (
        df_raw.iloc[header_row]
        .astype(str)
        .str.strip()
    )

    # --------------------------------------------------------
    # Membuat nama kolom menjadi unik
    # --------------------------------------------------------

    kolom_baru = []
    jumlah_kolom = {}

    for kolom in df.columns:

        if kolom not in jumlah_kolom:

            jumlah_kolom[kolom] = 0
            kolom_baru.append(kolom)

        else:

            jumlah_kolom[kolom] += 1

            kolom_baru.append(
                f"{kolom}_{jumlah_kolom[kolom]}"
            )

    df.columns = kolom_baru

    # --------------------------------------------------------
    # Menghapus kolom tanpa nama
    # --------------------------------------------------------

    df = df.loc[
        :,
        ~df.columns.isin(["nan", "None", ""])
    ]

    # --------------------------------------------------------
    # Menambahkan informasi sumber sheet
    # --------------------------------------------------------

    df["Source Sheet"] = sheet

    # --------------------------------------------------------
    # Menghapus baris yang seluruh datanya kosong
    # --------------------------------------------------------

    df = df.dropna(how="all")

    # --------------------------------------------------------
    # Menyimpan data ke list
    # --------------------------------------------------------

    data_gabungan.append(df)

    print(f"  Data ditemukan : {len(df)} baris")


# ============================================================
# 5. VALIDASI HASIL PEMBACAAN SHEET
# ============================================================

if not data_gabungan:

    raise ValueError(
        "Tidak ada sheet yang berhasil diproses."
    )


# ============================================================
# 6. MENGGABUNGKAN SELURUH DATA
# ============================================================

print("\n" + "=" * 60)
print("MENGGABUNGKAN SELURUH DATA")
print("=" * 60)

df_gabungan = pd.concat(
    data_gabungan,
    ignore_index=True,
    sort=False
)


# ============================================================
# 7. MEMBERSIHKAN NAMA KOLOM
# ============================================================

df_gabungan.columns = (
    df_gabungan.columns
    .astype(str)
    .str.strip()
)


# ============================================================
# 8. MEMBERSIHKAN NILAI KOSONG
# ============================================================

# Mengubah string kosong atau hanya berisi spasi
# menjadi nilai NA

df_gabungan = df_gabungan.replace(
    r"^\s*$",
    pd.NA,
    regex=True
)

# Mengubah beberapa placeholder menjadi NA

df_gabungan = df_gabungan.replace(
    [
        "nan",
        "NaN",
        "None",
        "-"
    ],
    pd.NA
)


# ============================================================
# 9. INFORMASI DATA HASIL PENGGABUNGAN
# ============================================================

print("\n" + "=" * 60)
print("HASIL PENGGABUNGAN DATA")
print("=" * 60)

print(f"Jumlah baris : {len(df_gabungan)}")
print(f"Jumlah kolom : {len(df_gabungan.columns)}")

print("\nDaftar kolom:")

for nomor, column in enumerate(
    df_gabungan.columns,
    start=1
):

    print(f"{nomor}. {column}")


# ============================================================
# 10. MEMBUAT FOLDER OUTPUT
# ============================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# 11. MENYIMPAN DATA HASIL PREPROCESSING
# ============================================================

df_gabungan.to_excel(
    OUTPUT_FILE,
    index=False
)


# ============================================================
# 12. INFORMASI SELESAI
# ============================================================

print("\n" + "=" * 60)
print("PROSES SELESAI")
print("=" * 60)

print("File hasil penggabungan disimpan di:")
print(OUTPUT_FILE)