# MeteNusa — Dashboard Jambu Mete NTT

Aplikasi Streamlit untuk menampilkan hasil integrasi dataset jambu mete Nusa Tenggara Timur periode 2022–2025 sesuai panduan Neon + Google Colab yang diberikan.

## Isi dashboard

- Ikhtisar produksi, luas TM, produktivitas tertimbang, dan cakupan wilayah.
- Analisis tren produksi dan peringkat kabupaten/kota.
- Analisis produktivitas sumber dibandingkan hasil hitung (produksi × 1.000 ÷ luas TM).
- Struktur areal TM, TBM, dan TT/TR.
- Tabel data terintegrasi dengan pencarian dan unduhan CSV.
- Pemeriksaan jumlah baris, kelengkapan kolom, duplikasi kode-tahun, serta selisih produktivitas.

## Cara kerja sesuai panduan

Panduan membangun lima project database sumber (`db_PRODUKSI`, `db_PRODUKTIVITAS`, `db_TM`, `db_TBM`, `db_TT_TR`) dan satu project pusat (`db_PUSAT_JAMBU_METE`). Google Colab mengambil lima tabel sumber dan menyinkronkannya ke tabel `jambu_mete_pusat`. Aplikasi ini membaca tabel pusat tersebut.

Target isi tabel pusat adalah 88 baris: 22 kabupaten/kota × 4 tahun (2022–2025). Lima dataset sumber masing-masing berisi 88 record, sehingga Colab memproses 440 record sumber untuk memperbarui 88 baris gabungan berdasarkan primary key `(kode_wilayah, tahun)`.

## Struktur folder

```text
JAMBU_METE_NTT/
├── streamlit_app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── data/
│   └── jambu_mete_referensi_lampiran.csv
└── database/
    ├── jambu_mete_pusat.sql
    └── cek_hasil_integrasi.sql
```

## Deploy melalui GitHub dan Streamlit Community Cloud

1. Ekstrak ZIP proyek.
2. Buat repository baru di GitHub, misalnya `metenusa-jambu-mete-ntt`.
3. Unggah seluruh isi folder proyek ke root repository (pastikan `streamlit_app.py` berada di root).
4. Buka https://share.streamlit.io dan masuk dengan akun GitHub.
5. Pilih **Create app**, lalu pilih repository, branch `main`, dan main file path `streamlit_app.py`.
6. Deploy.
7. Agar aplikasi membaca Neon, buka pengaturan aplikasi di Streamlit Community Cloud, buka bagian **Secrets**, lalu masukkan:

```toml
NEON_DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"
```

Gunakan connection string project `db_PUSAT_JAMBU_METE`, bukan salah satu project sumber. Jangan unggah password atau `secrets.toml` ke GitHub.

## Menjalankan secara lokal

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Opsional, buat `.streamlit/secrets.toml` berisi `NEON_DATABASE_URL` seperti contoh di `secrets.toml.example`.

## Mode pratinjau dan mode Neon

- Tanpa secret Neon, aplikasi membaca `data/jambu_mete_referensi_lampiran.csv` yang diekstrak dari Lampiran A.1–A.5 dokumen panduan. Ini adalah mode pratinjau/offline, bukan data yang diketik secara acak.
- Jika `NEON_DATABASE_URL` tersedia dan tabel pusat berisi baris, aplikasi menggunakan data live dari Neon.
- Jika koneksi gagal atau tabel pusat kosong, aplikasi kembali ke CSV pratinjau dan menampilkan peringatan di sidebar.

## Catatan metodologis

- Produktivitas tertimbang provinsi dihitung sebagai `SUM(produksi_ton) * 1000 / SUM(luas_tm_ha)`.
- `produktivitas_kg_ha` ditampilkan sebagai nilai produktivitas dari dataset sumber. `produktivitas_hitung` adalah hasil hitung dari produksi dan luas TM. Selisih keduanya menjadi bahan pemeriksaan, bukan bukti otomatis bahwa salah satu data salah.
- Kolom `status_data` dan `produktivitas_hitung` pada tabel pusat boleh tetap NULL setelah mengikuti kode sinkronisasi Colab yang ada; aplikasi menghitung indikator ini saat menampilkan data. File SQL opsional dapat dijalankan setelah sinkronisasi untuk mengisi kolom tersebut di Neon.
- Angka CSV mengikuti Lampiran A.1–A.5 pada dokumen panduan pengguna. Untuk publikasi akademik, cocokkan kembali dengan sumber statistik primer yang dipakai saat menyusun panduan.
