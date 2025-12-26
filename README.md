# Analisis Kepuasan Mahasiswa Menggunakan Rough Set Theory

Proyek ini merupakan implementasi dari mata kuliah **Sistem Samar dan Sistem Berbasis Pengetahuan**. Fokus utama adalah menganalisis tingkat kepuasan mahasiswa/i terhadap fasilitas Musholla Universitas Muhammadiyah Kalimantan Timur menggunakan dua model himpunan kasar (Rough Set).

## 📌 Deskripsi Proyek
Proyek ini menggunakan data kuesioner (100+ responden) yang diproses untuk mencari **Reduct** (kumpulan atribut paling esensial) dan mengukur tingkat konsistensi data dalam menentukan keputusan klasifikasi ("Puas" atau "Tidak Puas").

## 🛠️ Model yang Diimplementasikan
Terdapat dua model utama yang digunakan sesuai dengan instruksi UAS:

1.  **Model Rough Set Pawlak (Klasik)**
    * Menggunakan pendekatan konsistensi ketat (relasi ekivalen).
    * Menghitung Gamma ($\gamma$) untuk mengukur wilayah positif tanpa toleransi kesalahan.
    * Melakukan reduksi atribut secara *ascending* untuk menemukan atribut kunci.

2.  **Variable Precision Rough Set (VPRS)**
    * Menggunakan pendekatan konsistensi fleksibel dengan parameter $\beta = 0.7$.
    * Mengizinkan toleransi ketidakkonsistenan hingga 30%.
    * Melakukan seleksi atribut secara *descending* berdasarkan nilai signifikansi.