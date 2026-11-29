# Case 26 · Gudang terbakar

Seluruh kasus mulai dari dataset final kelompok. TC-04 meneruskan state pada setiap baris event. TC-05, TC-06 dan TC-07 menghapus lebih dari satu ID dalam satu batch. TC-08 memulihkan graf kandidat terlebih dahulu lalu membangun lagi.

| Kasus | Gangguan di dalam kasus | Solusi akhir | Panjang aktif | Kabel terpilih | Komponen | Akses N01 |
|---|---|---|---:|---:|---:|---:|
| TC-01 | Kondisi awal | MST | 184,42 m | 28 | 1 | 29/29 |
| TC-02 | R01 | MST | 184,42 m | 28 | 1 | 29/29 |
| TC-03 | R03 | MST | 193,30 m | 28 | 1 | 29/29 |
| TC-04 | R01, lalu R03, lalu R51, lalu R52, lalu R05 | MSF | 182,76 m | 27 | 2 | 18/29 |
| TC-05 | R51 dan R52 | MSF | 165,40 m | 27 | 2 | 18/29 |
| TC-06 | R05 dan R06 | MSF | 181,42 m | 27 | 2 | 28/29 |
| TC-07 | Semua kabel | MSF | 0,00 m | 0 | 29 | 1/29 |
| TC-08 | R03, reset, bangun ulang | MST | 184,42 m | 28 | 1 | 29/29 |

TC-04 melewati 184,42 → 184,42 → 193,30 → 203,08 → 174,28 → 182,76 m. Setelah kedua sambungan antarlantai rusak, perubahan berikutnya masih dapat memperbarui pohon di dalam satu komponen. Pada TC-05, R52 bisa tercatat sebagai pengganti sementara ketika R51 dihapus, kemudian hilang saat ID berikutnya dalam batch diproses. Hanya forest akhir batch yang menjadi solusi snapshot. Pada dua kasus yang menghapus pasangan kabel sama tetapi riwayat sebelumnya berbeda, jumlah dan berat kabel akhir dapat berbeda.

Data setiap langkah dan kedua solver terdapat di [experiments.csv](output/experiments.csv). Urutan ID yang seri mengikuti ID kabel sebagai pemutus hasil seri. Kebenaran optimalitas diuji terhadap total panjang dan komponen sehingga pohon yang berbeda dengan bobot minimum sama juga dapat lolos.
