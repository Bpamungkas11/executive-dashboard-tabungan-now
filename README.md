# Executive Visual Dashboard - Tabungan NOW

Aplikasi Executive Visual Dashboard untuk pemantauan pembukaan rekening Tabungan NOW berdasarkan Campaign Marketing menggunakan metode K-Means dan CLARA.

## Teknologi
- Python
- Streamlit
- MySQL
- Pandas
- NumPy
- Plotly
- Scikit-learn

## Fitur
- Dashboard Monitoring pembukaan rekening.
- Analisis performa Campaign Marketing.
- Clustering menggunakan K-Means.
- Clustering menggunakan CLARA.
- Evaluasi hasil clustering.
- Manajemen akun pengguna berdasarkan hak akses.

## Struktur Project

```text
SKRIPSI/
├── dashboard/
│   ├── app.py
│   ├── utils.py
│   └── pages/
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   └── users.sql
├── src/
├── requirements.txt
└── README.md
```

## Instalasi

1. Clone repository.
2. Buat virtual environment.
3. Instal dependensi menggunakan `pip install -r requirements.txt`.
4. Siapkan database MySQL sesuai struktur pada folder `database`.
5. Konfigurasikan koneksi database melalui environment variables.
6. Jalankan aplikasi menggunakan `streamlit run dashboard/app.py`.

## Deployment

Aplikasi direncanakan untuk di-deploy menggunakan Streamlit Community Cloud dengan konfigurasi database dan kredensial melalui Streamlit Secrets.

## Catatan Keamanan

Dataset penelitian, file environment, kredensial database, dan informasi sensitif tidak disertakan dalam repository.