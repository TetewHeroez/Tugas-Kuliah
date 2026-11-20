LAPORAN CASE-BASED 2 - DWT HAAR (VERSI REVISI)

Isi paket:
1. laporan_casebased_haar.tex     Naskah LaTeX lengkap.
2. analisis_haar.py              Program verifikasi dan pembuat grafik.
3. grafik_data_AB.png            Grafik perbandingan Data A dan B.
4. grafik_koefisien_detail.png   Grafik detail pada tiga resolusi.

Cara menggunakan:
- Semua berkas perlu berada dalam folder yang sama.
- PDF dapat dibangun dengan menjalankan pdflatex dua kali pada
  laporan_casebased_haar.tex. Paket LaTeX yang digunakan tercantum di preamble.
- Grafik sudah disediakan. Untuk menghitung ulang, jalankan:
    python3 analisis_haar.py
  (Memerlukan NumPy dan Matplotlib.)

Catatan:
- Data awal dianggap sebagai c4; tahap pertama menghasilkan c3 dan d3.
- Hasil kunci: Delta d3 = 0, Delta d2 = (0,0,-6,0),
  dan Delta d1 = (0,3*sqrt(2)).
- Naskah menggunakan format laporan ringkas dengan lampiran panduan presentasi.
