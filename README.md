# Simulator MST Gudang · Kelompok 5B

**Matematika Diskrit Lanjut · D4 Teknik Informatika 2B**

- Alfina Azizah Anggrhaeni (251524034)
- Alia Ardani (251524035)
- Nazwa Rizqika Azzahra (251524060)
- Shahnaz Saskia Putri (251524062)

Simulator membandingkan Kruskal dan Dynamic MST saat kabel jaringan deteksi kebakaran pada gudang dua lantai putus. Graf awal memiliki 29 perangkat dan 52 kabel kandidat. Kedua algoritma memilih 28 kabel dengan panjang total minimum **184,42 m**. Saat ada gangguan, Kruskal menghitung ulang seluruh pohon. Dynamic MST mempertahankan pohon sebelumnya dan mencari pengganti jika kabel yang terputus merupakan anggota pohon.

## Menjalankan di Windows

Buka PowerShell di folder `B5_TUBES_GRAPH`. Gunakan Python 3.11 atau 3.12. Siapkan lingkungan proyek sekali dengan perintah berikut.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Untuk memeriksa delapan skenario di terminal, jalankan perintah berikut. Setiap skenario dimulai dari graf awal. Program mengembalikan kode keluar 1 jika ada hasil yang berbeda dari target.

```powershell
.\.venv\Scripts\python.exe uji_terminal.py
```

Untuk membuka dashboard, jalankan server berikut lalu buka [simulator lokal](http://127.0.0.1:8000). Gunakan `--port 8080` jika port 8000 sedang dipakai. Tekan Ctrl+C untuk menghentikan server.

```powershell
.\.venv\Scripts\python.exe app.py
```

1. Klik **Bangun MST**, lalu **Selesaikan**. Kedua panel menunjukkan **184,42 m** dan akses ke N01 sebesar **29/29**.
2. Masukkan **R03**, klik **Bakar edge**, lalu **Selesaikan**. Dynamic MST memilih **R04** sebagai pengganti. Total kedua algoritma menjadi **193,30 m**.
3. Klik **Reset graf** lalu bangun kembali MST. Putuskan **R51, R52** dalam satu iterasi. Jaringan terpisah menjadi dua komponen dengan total **165,40 m** dan **18/29** perangkat terhubung ke N01.

Untuk menyimpan hasil sesi web, buka **Riwayat simulasi dan ekspor** sebelum menekan reset.

## Pengujian dan eksperimen

Jalankan dari folder proyek dengan interpreter yang sama.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m scripts.run_simulation --interactive
.\.venv\Scripts\python.exe -m scripts.run_simulation --plan
.\.venv\Scripts\python.exe -m scripts.run_simulation --case TC-05
.\.venv\Scripts\python.exe -m scripts.run_simulation --fail R01 R03 R51,R52 --export output/sesi.json
.\.venv\Scripts\python.exe -m scripts.run_experiments
.\.venv\Scripts\python.exe -m scripts.run_benchmark
.\.venv\Scripts\python.exe -m scripts.run_benchmark --synthetic --rounds 5 --batch 8
```

Eksperimen menulis CSV, JSON, dan jejak langkah ke `output/`. Benchmark mengukur waktu algoritma tanpa animasi dan pencatatan jejak. Untuk memeriksa interaksi desktop dan ponsel secara otomatis, pasang Playwright di lingkungan yang sama lalu gunakan Chrome lokal.

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m scripts.check_web --chromium "C:\Program Files\Google\Chrome\Application\chrome.exe"
```

## Berkas acuan

- [Skenario YAML](cases/scenarios/case_26_gudang_terbakar.yaml) memuat topologi, kalibrasi panjang kabel, dan urutan gangguan. Bobot dihitung dalam sentimeter dan ditampilkan dalam meter.
- [Target pengujian](cases/scenarios/case_26_gudang_terbakar/failure_scenarios.yaml) memuat hasil yang diharapkan untuk TC-01 sampai TC-08. [Ringkasan kasus](CASESS.md) menjelaskan perubahan jaringan.
- [Tutorial](TUTORIAL.md) menjelaskan kontrol dashboard, cara membaca graf, dan ekspor. [Glosarium](GLOSSARY.md) menjelaskan metrik dan jenis langkah algoritma.
