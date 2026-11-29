# Menjalankan dan menjelaskan simulasi

## Membangun pohon pertama

Dari folder proyek, gunakan lingkungan Python yang dijelaskan di [README](README.md) untuk menjalankan `app.py`. Buka halaman lokal dan pilih **Bangun MST**. Kruskal mengurutkan kabel berdasarkan sentimeter, lalu ID. Setiap kali dua komponen berbeda disambungkan, satu kabel masuk ke pohon. Dynamic MST memakai proses yang sama pada inisialisasi sekaligus menyimpan daftar ketetanggaan pohon. Pilih **Selesaikan**. Kedua panel menunjukkan 184,42 m, 28 kabel terpilih dan akses 29/29 ke N01.

## Menunjukkan perbedaan saat gangguan

1. Dari kondisi awal, ketik **R01** atau pilih dari daftar. Kabel ini berstatus kandidat. Setelah **Bakar edge**, perhatikan bahwa Kruskal memulai pengurutan lagi, sedangkan Dynamic MST langsung mempertahankan hasilnya.
2. Ketik **R03**. Gunakan **Pause** saat Dynamic MST menampilkan komponen yang terbelah. **Play** melanjutkan. Pada akhir iterasi, R04 menggantikan R03. Setelah kedua gangguan ini, panjang total menjadi 193,30 m.
3. Untuk demonstrasi dua lantai yang independen, **Reset graf**, **Bangun MST**, **Selesaikan**, kemudian ketik **R51, R52**. Kedua ID diproses dalam satu iterasi. Layar menampilkan dua komponen dan akses 18/29 ke panel. Sebanyak 11 perangkat di lantai 2 masih saling terhubung dalam komponennya sendiri.
4. Lihat daftar **Kabel terpilih** di bawah metrik tiap algoritma. Angka 165,40 m menjumlahkan dua pohon MSF. Panjang lebih kecil terjadi bersamaan dengan berkurangnya cakupan ke panel.

Pada layar laptop atau desktop, mode **Berdampingan** menampilkan dua graf. Untuk memberi setiap graf lebar penuh, centang **Opsi → Graf selebar layar**. Di layar kecil, kedua graf otomatis tersusun atas–bawah. Tombol **Denah** di ujung legenda membuka penggeser vertikal. Geser ke bawah untuk meredupkan denah hingga 0%, atau ke atas untuk memperjelasnya. Pengaturan berlaku pada kedua graf dan hanya memengaruhi gambar latar.

Di kepala setiap graf, **+** memperbesar, **−** memperkecil, dan **Fit** mengembalikan seluruh denah dua lantai ke dalam panel. Ctrl + roda mouse memperbesar atau memperkecil panel di bawah penunjuk. Seret graf untuk pan. Kedua panel dapat disinkronkan melalui **Opsi**. Klik kabel untuk memasukkannya ke input kelompok, atau ketik beberapa ID dengan koma. Arahkan penunjuk ke perangkat untuk melihat ruang, lantai dan statusnya. Di Opsi, aktifkan **Rute kabel terpilih**, kemudian ketik atau klik satu ID. Garis ungu memperlihatkan rute konseptual melalui sumbu koridor. Gambar penghubung dua lantai menunjukkan transisi antardenah. Rumus memakai tinggi 4 m untuk transisi tersebut.

Garis graf normal menggambarkan pasangan endpoint dengan lengkungan agar perangkat mudah dibaca. Panjang gambar garis ini tidak dipakai sebagai bobot. Bobot berasal dari jalur pada denah. N01 memakai penanda kotak, garis putus-putus bersilang menandai kabel rusak, dan garis luar putus-putus pada vertex menunjukkan hilangnya akses panel. Api dan bunyi menunjukkan waktu pemutaran trace gangguan. Sistem mematikan audio pada pause, selesai, skip, atau reset. Preferensi sistem untuk pengurangan gerak langsung menampilkan hasil.

## Rekaman hasil

Panel **Riwayat simulasi dan ekspor** memuat iterasi sesi aktif dan unduhan CSV atau JSON. Untuk menampilkan hasil delapan test case langsung di terminal, jalankan `.\.venv\Scripts\python.exe uji_terminal.py` dari folder proyek. Simpan hasil sesi sebelum reset atau menutup halaman. Di CLI, gunakan `--export output/sesi.json` untuk merekam trace. Setiap item dalam `selected_edge_ids` adalah anggota himpunan kabel terpilih.

`output/experiments.csv` mengandung satu baris per algoritma per snapshot. TC-08 memiliki dua baris kondisi awal untuk masing-masing algoritma, dibedakan oleh kolom `snapshot` sebelum dan sesudah reset. Tabel benchmark memakai waktu solver dengan trace dimatikan. Tampilan sesi memakai satu pengukuran nyata dengan trace. Analisis kecepatan untuk video sebaiknya mengutip tabel benchmark dan kondisi pengukurannya.
