from pathlib import Path
import pandas as pd
import re

# ============================================================
# MASKING DATA MENTAH - SHEET TABFEB
# Semua atribut/kolom dipertahankan.
# Kolom sensitif tertentu dilakukan masking.
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "preprocessing"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Cari file Excel sumber secara aman
candidates = list(RAW_DIR.glob("*.xlsx")) + list(RAW_DIR.glob("*.xlsm"))

if len(candidates) == 0:
    raise FileNotFoundError(
        f"Tidak ada file Excel ditemukan di folder: {RAW_DIR}\n"
        "Silakan masukkan file Excel mentah ke folder data/raw."
    )

if len(candidates) > 1:
    print("Ditemukan beberapa file Excel:")
    for i, file in enumerate(candidates, start=1):
        print(f"{i}. {file.name}")
    raise RuntimeError(
        "Terdapat lebih dari satu file Excel. "
        "Sisakan satu file sumber atau tentukan nama file secara manual."
    )

INPUT_FILE = candidates[0]
OUTPUT_FILE = OUTPUT_DIR / "dataset_TABFEB_masked_raw.xlsx"

SHEET_NAME = "TABFEB"
HEADER_ROW = 3  # Excel baris ke-4, karena pandas dimulai dari 0

KOLOM_MASKING = [
    "NIK",
    "CIF",
    "Acc Number",
    "No. Handphone",
    "Email"
]


def clean_value(value):
    """Membersihkan nilai kosong dan akhiran .0 dari angka."""
    if pd.isna(value):
        return pd.NA

    value = str(value).strip()

    if value == "" or value.lower() in {
        "nan", "none", "null", "n/a", "na", "-"
    }:
        return pd.NA

    # Menghapus .0 yang biasanya muncul karena pembacaan Excel sebagai float
    if re.fullmatch(r"\d+\.0", value):
        value = value[:-2]

    return value


def mask_digits(value, last_digits=5):
    """Masking data angka, hanya mempertahankan digit terakhir."""
    value = clean_value(value)

    if pd.isna(value):
        return pd.NA

    value = str(value)
    digits_only = re.sub(r"\D", "", value)

    if digits_only == "":
        return "[MASKED]"

    if len(digits_only) <= last_digits:
        return "*" * len(digits_only)

    return "*" * (len(digits_only) - last_digits) + digits_only[-last_digits:]


def mask_email(value):
    """Masking email dengan tetap mempertahankan bentuk umum email."""
    value = clean_value(value)

    if pd.isna(value):
        return pd.NA

    value = str(value)

    if "@" not in value:
        return "[MASKED_EMAIL]"

    local_part, domain = value.split("@", 1)

    if len(local_part) <= 2:
        masked_local = "*" * len(local_part)
    else:
        masked_local = local_part[0] + "*" * (len(local_part) - 2) + local_part[-1]

    domain_parts = domain.split(".")
    domain_name = domain_parts[0]
    domain_extension = ".".join(domain_parts[1:]) if len(domain_parts) > 1 else ""

    if len(domain_name) <= 2:
        masked_domain = "*" * len(domain_name)
    else:
        masked_domain = domain_name[0] + "*" * (len(domain_name) - 1)

    return (
        f"{masked_local}@{masked_domain}.{domain_extension}"
        if domain_extension
        else f"{masked_local}@{masked_domain}"
    )


print("=" * 65)
print("MASKING DATA MENTAH - SHEET TABFEB")
print("=" * 65)
print(f"File input : {INPUT_FILE}")
print(f"Sheet      : {SHEET_NAME}")

# Membaca SEMUA kolom pada sheet, bukan hanya atribut tertentu
df = pd.read_excel(
    INPUT_FILE,
    sheet_name=SHEET_NAME,
    header=HEADER_ROW,
    dtype=object
)

# Menghapus kolom tanpa nama yang benar-benar kosong saja
df = df.loc[:, ~df.columns.astype(str).str.match(r"^Unnamed")]

# Menjaga seluruh atribut asli
df_masked = df.copy()

# Membersihkan nilai pada seluruh kolom tanpa menghapus kolom
for column in df_masked.columns:
    df_masked[column] = df_masked[column].apply(clean_value)

# Melakukan masking hanya pada kolom sensitif yang tersedia
for column in KOLOM_MASKING:
    if column not in df_masked.columns:
        print(f"PERINGATAN: Kolom '{column}' tidak ditemukan, dilewati.")
        continue

    if column == "Email":
        df_masked[column] = df_masked[column].apply(mask_email)
    else:
        df_masked[column] = df_masked[column].apply(mask_digits)

# Laporan masking
laporan = pd.DataFrame({
    "Kolom": KOLOM_MASKING,
    "Status": [
        "Dimasking" if kolom in df.columns else "Kolom tidak ditemukan"
        for kolom in KOLOM_MASKING
    ],
    "Jumlah Baris": [
        len(df) if kolom in df.columns else 0
        for kolom in KOLOM_MASKING
    ]
})

# Distribusi Pembukaan Via jika kolom tersedia
if "Pembukaan Via" in df_masked.columns:
    distribusi_via = (
        df_masked["Pembukaan Via"]
        .fillna("Missing")
        .value_counts(dropna=False)
        .rename_axis("Pembukaan Via")
        .reset_index(name="Jumlah")
    )
else:
    distribusi_via = pd.DataFrame()

with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
    # Data mentah TABFEB dengan seluruh atribut dan masking
    df_masked.to_excel(writer, sheet_name="TABFEB_Masked_Raw", index=False)

    # Laporan proses masking
    laporan.to_excel(writer, sheet_name="Laporan_Masking", index=False)

    # Distribusi channel jika tersedia
    if not distribusi_via.empty:
        distribusi_via.to_excel(writer, sheet_name="Distribusi_Via", index=False)

print("\nPROSES SELESAI")
print(f"Jumlah baris  : {len(df_masked)}")
print(f"Jumlah kolom  : {len(df_masked.columns)}")
print(f"Output        : {OUTPUT_FILE}")
print("\nSeluruh atribut dipertahankan.")
print("Masking diterapkan pada: NIK, CIF, Acc Number, No. Handphone, dan Email.")
