# PANDUAN PENGUJIAN APLIKASI

## 1. Tujuan Pengujian

Pengujian dilakukan untuk memastikan bahwa aplikasi Smart Scholarship Selection System dapat berjalan sesuai dengan fungsi yang telah dirancang. Pengujian mencakup validasi data pendaftar, perhitungan kriteria beasiswa, proses seleksi, penyimpanan data, serta performa aplikasi.

## 2. Metode Pengujian

Pengujian menggunakan metode Black Box Testing dan pengujian fungsional melalui file `AllTests.java`.

Setiap skenario pengujian memiliki hasil yang diharapkan untuk memastikan fungsi aplikasi berjalan dengan benar.

## 3. Daftar Skenario Pengujian

| ID | Skenario Pengujian | Hasil yang Diharapkan |
|---|---|---|
| TC-01 | Membuat data pendaftar valid | Data pendaftar berhasil dibuat |
| TC-02 | Memasukkan IPK di luar rentang 0–4 | Sistem menolak data |
| TC-03 | Memasukkan email tidak valid | Sistem menolak data |
| TC-04 | Menggunakan total bobot kriteria bukan 100% | Sistem menolak bobot |
| TC-05 | Memasukkan bobot negatif | Sistem menolak bobot |
| TC-06 | Menghitung skor akademik | Skor sesuai dengan nilai IPK |
| TC-07 | Menghitung skor ekonomi | Skor sesuai dengan penghasilan |
| TC-08 | Menghitung poin prestasi melebihi batas | Skor maksimum tetap 100 |
| TC-09 | Memproses pendaftar dengan IPK rendah | Pendaftar dinyatakan tidak layak |
| TC-10 | Memproses dokumen yang belum diverifikasi | Status kelayakan berubah setelah verifikasi |
| TC-11 | Melakukan pendaftaran ganda | Sistem menolak pendaftaran |
| TC-12 | Melakukan pemeringkatan pendaftar | Peringkat dan kuota sesuai ketentuan |
| TC-13 | Menguji nilai yang sama | Sistem menerapkan aturan tie-break |
| TC-14 | Melakukan seleksi tanpa pendaftar | Sistem menampilkan pengecualian data |
| TC-15 | Membuat beasiswa dengan kuota 0 | Sistem menolak data |
| TC-16 | Menguji polimorfisme jenis beasiswa | Perbedaan tipe dan persyaratan terdeteksi |
| TC-17 | Menyimpan dan memuat data CSV | Data berhasil disimpan dan dimuat kembali |
| TC-18 | Membaca file CSV yang rusak | Sistem menampilkan StorageException |
| TC-19 | Menguji proses melalui facade | Proses pendaftaran, seleksi, dan ekspor berhasil |
| TC-20 | Menguji performa 2.000 pendaftar | Proses seleksi selesai kurang dari 2 detik |

## 4. Cara Menjalankan Pengujian

Pengujian dapat dijalankan melalui terminal menggunakan perintah berikut:

```bash
./run.sh test
```

Perintah tersebut menjalankan seluruh skenario pengujian yang terdapat pada file `AllTests.java`.

## 5. Hasil Pengujian

Hasil setiap pengujian ditampilkan melalui terminal dengan dua status, yaitu:

- **PASS:** Pengujian berhasil dan hasil sesuai dengan yang diharapkan.
- **FAIL:** Pengujian gagal karena hasil tidak sesuai dengan yang diharapkan.

Pada akhir proses, sistem menampilkan jumlah pengujian yang berhasil, gagal, dan total seluruh pengujian.

## 6. Kesimpulan

Dokumentasi pengujian ini dibuat sebagai panduan untuk memahami skenario pengujian pada aplikasi Smart Scholarship Selection System. Dengan adanya pengujian tersebut, setiap fungsi utama aplikasi dapat diperiksa sehingga membantu memastikan ketepatan proses pengelolaan dan seleksi beasiswa.
