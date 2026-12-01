import pandas as pd
from pathlib import Path


# ============================================================
# 1. KONFIGURASI PROJECT
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "preprocessing"
    / "dataset_gabungan.xlsx"
)


# ============================================================
# 2. MEMBACA DATASET
# ============================================================

print("\n" + "=" * 60)
print("AUDIT DATASET HASIL PENGGABUNGAN")
print("=" * 60)

df = pd.read_excel(
    INPUT_FILE,
    dtype=object
)

print(f"Jumlah baris : {len(df)}")
print(f"Jumlah kolom : {len(df.columns)}")


# ============================================================
# 3. INFORMASI KOLOM
# ============================================================

print("\n" + "=" * 60)
print("DAFTAR KOLOM")
print("=" * 60)

for nomor, column in enumerate(df.columns, start=1):

    print(f"{nomor}. {column}")


# ============================================================
# 4. JUMLAH DATA KOSONG
# ============================================================

print("\n" + "=" * 60)
print("PEMERIKSAAN DATA KOSONG")
print("=" * 60)

jumlah_kosong = df.isna().sum()

persentase_kosong = (
    jumlah_kosong / len(df) * 100
).round(2)

audit_kosong = pd.DataFrame({
    "Kolom": df.columns,
    "Jumlah Kosong": jumlah_kosong.values,
    "Persentase Kosong (%)": persentase_kosong.values
})

audit_kosong = audit_kosong.sort_values(
    by="Jumlah Kosong",
    ascending=False
)

print(audit_kosong.to_string(index=False))


# ============================================================
# 5. JUMLAH DATA UNIK
# ============================================================

print("\n" + "=" * 60)
print("JUMLAH DATA UNIK")
print("=" * 60)

jumlah_unik = df.nunique(
    dropna=True
)

audit_unik = pd.DataFrame({
    "Kolom": df.columns,
    "Jumlah Unik": jumlah_unik.values
})

audit_unik = audit_unik.sort_values(
    by="Jumlah Unik",
    ascending=False
)

print(audit_unik.to_string(index=False))


# ============================================================
# 6. PEMERIKSAAN KODE MARKETING
# ============================================================

if "Kode Marketing" in df.columns:

    print("\n" + "=" * 60)
    print("DAFTAR KODE MARKETING")
    print("=" * 60)

    kode_marketing = (
        df["Kode Marketing"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    print(
        kode_marketing
        .value_counts()
        .to_string()
    )


# ============================================================
# 7. PEMERIKSAAN PEMBUKAAN VIA
# ============================================================

if "Pembukaan Via" in df.columns:

    print("\n" + "=" * 60)
    print("DAFTAR PEMBUKAAN VIA")
    print("=" * 60)

    pembukaan_via = (
        df["Pembukaan Via"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    print(
        pembukaan_via
        .value_counts()
        .to_string()
    )


# ============================================================
# 8. PEMERIKSAAN TANGGAL PEMBUKAAN
# ============================================================

if "Tanggal Pembukaan" in df.columns:

    print("\n" + "=" * 60)
    print("PEMERIKSAAN TANGGAL PEMBUKAAN")
    print("=" * 60)

    tanggal = pd.to_datetime(
        df["Tanggal Pembukaan"],
        errors="coerce"
    )

    print(
        f"Tanggal paling awal : {tanggal.min()}"
    )

    print(
        f"Tanggal paling akhir : {tanggal.max()}"
    )

    print(
        f"Tanggal tidak valid : {tanggal.isna().sum()}"
    )


# ============================================================
# 9. PEMERIKSAAN DUPLIKAT
# ============================================================

print("\n" + "=" * 60)
print("PEMERIKSAAN DUPLIKAT")
print("=" * 60)

jumlah_duplikat = df.duplicated().sum()

print(
    f"Jumlah baris duplikat : {jumlah_duplikat}"
)


# ============================================================
# 10. PEMERIKSAAN NIK
# ============================================================

if "NIK" in df.columns:

    print("\n" + "=" * 60)
    print("PEMERIKSAAN NIK")
    print("=" * 60)

    nik = (
        df["NIK"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    print(
        f"Jumlah NIK terisi : {len(nik)}"
    )

    print(
        f"Jumlah NIK unik : {nik.nunique()}"
    )

    print(
        f"Jumlah NIK duplikat : "
        f"{len(nik) - nik.nunique()}"
    )


# ============================================================
# 11. PEMERIKSAAN ACC NUMBER
# ============================================================

if "Acc Number" in df.columns:

    print("\n" + "=" * 60)
    print("PEMERIKSAAN ACC NUMBER")
    print("=" * 60)

    acc = (
        df["Acc Number"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    print(
        f"Jumlah Acc Number terisi : {len(acc)}"
    )

    print(
        f"Jumlah Acc Number unik : {acc.nunique()}"
    )

    print(
        f"Jumlah Acc Number duplikat : "
        f"{len(acc) - acc.nunique()}"
    )


# ============================================================
# 12. SELESAI
# ============================================================

print("\n" + "=" * 60)
print("AUDIT DATASET SELESAI")
print("=" * 60)