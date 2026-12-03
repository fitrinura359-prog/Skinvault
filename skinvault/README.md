# SkinVault — Aplikasi Manajemen Inventaris, Keamanan Kandungan & Penyusunan Rutinitas Skincare Terpadu

**Mata Kuliah:** Pemrograman Berbasis Objek (OOP) — Semester Gasal 2026/2027  
**Program Studi:** S-1 Kecerdasan Artifisial, FMIPA — Universitas Negeri Surabaya  
**Kelas:** 2025C  

## Anggota Kelompok
1. **Fitri Nur Aini** (25032014080)
2. **Muhamad Halim Pratama** (25032014016)
3. **Brilian Nur Muhammad** (25032014002)

## Fitur Utama
1. **Skin Profile & Ingredient Blacklist Guard:** Memvalidasi kandungan produk baru terhadap daftar bahan pemicu iritasi/alergi milik pengguna.
2. **PAO Lifecycle & Patch Test Tracker:** Menghitung sisa masa simpan setelah kemasan dibuka (*Period After Opening* / PAO) serta mengunci penggabungan produk baru (< 3 hari) dengan bahan aktif keras.
3. **Smart Layering Order & Conflict Checker:** Mengurutkan tahapan pemakaian pagi/malam otomatis berdasarkan viskositas tekstur (1 = cair hingga 4 = sunscreen) serta memblokir bentrok bahan aktif (`Exfoliator` vs `Retinoid`, atau `Sunscreen` pada malam hari).
4. **Cost-Per-Use & Auto-Restock Planner:** Menghitung biaya per pemakaian, estimasi tanggal habis berdasarkan frekuensi mingguan, dan memindahkan produk habis/mendekati batas PAO ke daftar prioritas belanja ulang.

## Kebutuhan Instalasi & Cara Menjalankan
1. Pastikan **Python 3.10** atau versi lebih baru telah terpasang.
2. Instal library GUI `customtkinter`:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi dari folder `skinvault`:
   ```bash
   python main.py
   ```
