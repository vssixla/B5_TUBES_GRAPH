# SIMULATOR MST GUDANG — KELOMPOK 5B

**Tugas Besar Matematika Diskrit Lanjut · D4 Teknik Informatika 2B**

![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-8E9546)
![Domain](https://img.shields.io/badge/Domain-Minimum%20Spanning%20Tree-8E9546)
![Graf](https://img.shields.io/badge/Graf-29%20Vertex%20%7C%2052%20Edge-BBCA6F)
![Pengujian](https://img.shields.io/badge/Hasil%20tersimpan-80%20tests%20passed-8E9546)

> Optimasi jaringan komunikasi perangkat deteksi kebakaran pada gudang dua lantai menggunakan Kruskal (Basic) dan Decremental Dynamic MST (Advance).

## DAFTAR ISI

- [Latar belakang](#latar-belakang)
- [Tujuan proyek](#tujuan-proyek)
- [Pemodelan graf](#pemodelan-graf)
- [Metodologi pembobotan](#metodologi-pembobotan)
- [Perbandingan algoritma](#perbandingan-algoritma)
- [Arsitektur pipeline](#arsitektur-pipeline)
- [Fitur simulator](#fitur-simulator)
- [Hasil pengujian dan eksperimen](#hasil-pengujian-dan-eksperimen)
- [Cara menjalankan program](#cara-menjalankan-program)
- [Struktur repositori](#struktur-repositori)
- [Keterbatasan dan pengembangan](#keterbatasan-dan-pengembangan)
- [Referensi](#referensi)
- [Anggota kelompok](#anggota-kelompok)

## LATAR BELAKANG

Proyek ini dilatarbelakangi oleh kebakaran di kawasan Pergudangan Kosambi Permai Extension, Kabupaten Tangerang, pada 16 September 2026. Berdasarkan pemberitaan [detikNews, 17 September 2026](https://news.detik.com/berita/d-8666588/kebakaran-28-gudang-di-kosambi-tangerang-dipicu-korslet-kerugian-rp-20-m), sebanyak 28 gudang terdampak dengan estimasi kerugian Rp20 miliar.

<p align="center">
  <img src="docs/bukti/berita.png" alt="Cuplikan sumber berita kebakaran gudang Kosambi" width="720">
</p>

Kejadian tersebut menjadi dasar untuk mengkaji risiko kerusakan kabel komunikasi pada sistem deteksi kebakaran. Apabila kabel terputus, perangkat berpotensi kehilangan konektivitas dengan Fire Alarm Control Panel (FACP) sebagai pusat pengendali.

Proyek ini tidak memodelkan penyebaran api maupun merekonstruksi instalasi gudang yang terbakar. Kami membangun simulasi satu gudang dua lantai untuk menganalisis konfigurasi sambungan minimum dan respons jaringan ketika terjadi gangguan kabel. Kerusakan jaringan alarm merupakan skenario hipotetis, bukan fakta yang dikonfirmasi oleh berita.

### ANALISIS AKAR MASALAH

<p align="center">
  <img src="docs/fishbone.svg" alt="Diagram Fishbone analisis akar masalah" width="850">
</p>

Fokus pemodelan adalah risiko kerusakan infrastruktur kabel yang menyebabkan hilangnya konektivitas antarperangkat. Permasalahan tersebut direpresentasikan sebagai perubahan himpunan edge pada graf berbobot.

## TUJUAN PROYEK

- Menentukan konfigurasi sambungan kabel dengan total panjang minimum yang menghubungkan seluruh perangkat.
- Memperbarui konfigurasi jaringan ketika satu atau beberapa kabel mengalami kerusakan, selama tersedia sambungan pengganti.
- Mengidentifikasi kondisi ketika jaringan tidak dapat dihubungkan kembali secara keseluruhan.
- Membandingkan kualitas solusi, waktu komputasi, dan jumlah operasi Kruskal dan Dynamic MST.

## PEMODELAN GRAF

<p align="center">
  <img src="static/denah.png" alt="Denah konseptual gudang dua lantai dan posisi perangkat" width="850">
</p>

Jaringan direpresentasikan sebagai graf **G = (V, E, w)**, dengan vertex sebagai modul komunikasi logis yang diasosiasikan dengan perangkat, edge sebagai sambungan kabel kandidat, dan bobot sebagai panjang jalur kabel dalam meter.

| Parameter | Nilai |
|---|---|
| Jumlah vertex | 29 (18 lantai 1, 11 lantai 2) |
| Jumlah edge kandidat | 52 |
| Pusat pengendali | N01 — Fire Alarm Control Panel |
| Jenis graf | Sederhana, tak berarah, berbobot positif, dinamis |
| Komponen awal | 1 |
| Representasi | Adjacency List |
| Total panjang kandidat | 481,10 m |

### ATURAN PEMBENTUKAN EDGE

| Jenis sambungan | Jumlah | Dasar pembentukan |
|---|---:|---|
| Utama | 23 | Penghubung koridor terdekat berdasarkan jarak horizontal |
| Alternatif | 23 | Penghubung koridor terdekat kedua pada lantai yang sama |
| Koridor | 4 | Modul koridor yang bertetangga |
| Antarlantai | 2 | R51 (N14–N22) dan R52 (N01–N23) |
| **Total** | **52** | |

Seluruh sambungan kandidat diasumsikan tersedia pada awal simulasi. Kategori utama dan alternatif tidak menentukan hasil MST; algoritma tetap memilih edge berdasarkan bobot dan konektivitas.

Dataset lengkap: [VERTEX](cases/scenarios/case_26_gudang_terbakar/nodes.csv) · [EDGE](cases/scenarios/case_26_gudang_terbakar/edges.csv) · [YAML](cases/scenarios/case_26_gudang_terbakar.yaml).

## METODOLOGI PEMBOBOTAN

Panjang kabel dipilih karena sesuai dengan fungsi objektif MST: meminimalkan jumlah panjang sambungan yang dipilih. Panjang dihitung mengikuti jalur koridor dan jalur vertikal konseptual, bukan jarak garis lurus atau delay komunikasi.

### DASAR DATA DAN ASUMSI

Spesifikasi gudang Blok N [Waringin Warehouse](https://waringinwarehouse.com/kosambi-permai/) dengan luas 610 m² digunakan sebagai pembanding skala denah, bukan ukuran aktual gudang yang terbakar.

<p align="center">
  <img src="docs/bukti/skala.png" alt="Spesifikasi gudang pembanding untuk estimasi skala" width="720">
</p>

Estimasi skala diperoleh dari perbandingan luas referensi dan luas bidang denah:

$$s = \sqrt{\frac{610}{1446(559+432)}} \approx 0.02063\ \text{m/piksel}$$

| Parameter | Nilai dalam model |
|---|---|
| Skala denah (s) | 0,02 m/piksel |
| Sumbu koridor lantai 1 | 905 piksel |
| Sumbu koridor lantai 2 | 427 piksel |
| Posisi horizontal jalur vertikal (r) | 1475 piksel |
| Selisih tinggi jalur antarlantai (h) | 4 m |

### FORMULA PEMBOBOTAN

**Sambungan satu lantai** — akses menuju koridor, lintasan sepanjang koridor, dan akses menuju perangkat tujuan.

$$w(u,v)=s(|y_u-c_f|+|x_u-x_v|+|y_v-c_f|)$$

**Sambungan antarlantai** — lintasan melalui koridor masing-masing lantai dan tambahan tinggi jalur vertikal.

$$w(u,v)=s(|y_u-c_f|+|x_u-r|+|x_v-r|+|y_v-c_g|)+h$$

Koordinat perangkat dinyatakan dengan (x, y), sedangkan c adalah koordinat sumbu koridor pada lantai terkait.

| Contoh edge | Perhitungan | Bobot |
|---|---|---:|
| R05 (N02–N15) | 0,02 × (109 + 41 + 0) | 3,00 m |
| R51 (N14–N22) | 0,02 × (328 + 423) + 4 | 19,02 m |

Bobot disimpan sebagai bilangan bulat dalam sentimeter untuk menjaga ketepatan perhitungan, lalu ditampilkan dalam meter. Standar pengkabelan menjadi konteks teknis; skala dan formula merupakan asumsi model kelompok, bukan ketentuan langsung dari standar.

## PERBANDINGAN ALGORITMA

### FUNGSI OBJEKTIF MST DAN MSF

Untuk setiap kondisi graf kandidat yang masih terhubung, program mencari pohon merentang dengan total bobot minimum:

$$\min_{T\in\mathcal{T}(G)}\sum_{e\in E(T)}w(e)$$

MST mencakup seluruh vertex tanpa siklus dan memiliki V − 1 edge. Jika graf kandidat terputus, MST global tidak lagi layak dibentuk. Program menghasilkan Minimum Spanning Forest (MSF) dengan V − C edge, dengan C sebagai jumlah komponen terhubung.

### KRUSKAL (BASIC)

Kruskal menggunakan strategi greedy: mengurutkan edge berdasarkan bobot, memilih edge yang menghubungkan komponen berbeda, dan mencegah siklus menggunakan Union-Find. Setelah gangguan, algoritma membentuk ulang MST/MSF dari graf terbaru (*full recomputation*).

### DECREMENTAL DYNAMIC MST (ADVANCE)

Dynamic MST menyimpan hasil pohon sebelumnya dan memperbaruinya ketika terjadi penghapusan edge (*decremental update*).

- Edge non-MST dihapus: pohon dipertahankan.
- Edge MST dihapus: pohon terpisah sementara, lalu algoritma mencari edge aktif berbobot minimum yang melintasi cut tersebut.
- Tidak ada edge pengganti: hasil menjadi atau tetap berupa MSF.

Pemilihan edge pengganti mengikuti *Cut Property*, sehingga pembaruan dapat mempertahankan optimalitas solusi pada graf yang tersedia.

| Aspek | Kruskal | Dynamic MST |
|---|---|---|
| Strategi | Full recomputation | Decremental update |
| Struktur data | Union-Find | Adjacency tree dan state pohon |
| Inisialisasi | O(V + E log E) | O(V + E log E) |
| Hapus satu edge pohon | O(V + E log E) | O(V + E) |
| Ruang | O(V + E) | O(V + E) |

Kompleksitas pembaruan Dynamic MST di atas berlaku untuk implementasi penghapusan satu edge pohon; penghapusan massal dapat memerlukan beberapa pembaruan.

## ARSITEKTUR PIPELINE

<p align="center">
  <img src="docs/pipeline.svg" alt="Arsitektur Input–Proses–Output simulator MST" width="850">
</p>

| Tahap | Proses |
|---|---|
| Input | Dataset YAML, koordinat vertex, edge, bobot, dan rencana gangguan |
| Proses | Validasi dataset → Adjacency List → MST awal → penghapusan edge → Kruskal/Dynamic MST → validasi solusi |
| Output | Visualisasi MST/MSF, panjang kabel, akses N01, jumlah komponen, waktu komputasi, jumlah operasi, CSV/JSON |

## FITUR SIMULATOR

- Visualisasi graf pada denah gudang dua lantai.
- Perbandingan proses Kruskal dan Dynamic MST dalam dashboard.
- Simulasi penghapusan satu atau beberapa edge secara kumulatif.
- Animasi gangguan dan langkah pembentukan atau pembaruan pohon.
- Penyajian metrik konektivitas, panjang kabel, waktu komputasi, dan validasi optimalitas.
- Reset graf serta ekspor riwayat simulasi.
- CLI untuk pengujian terstruktur dan eksperimen yang dapat diulang.

## HASIL PENGUJIAN DAN EKSPERIMEN

### HASIL OPTIMASI KONDISI NORMAL

| Parameter | Graf kandidat | Hasil MST kedua algoritma |
|---|---:|---:|
| Vertex | 29 | 29 |
| Edge | 52 | 28 |
| Total panjang | 481,10 m | **184,42 m** |
| Komponen | 1 | 1 |
| Akses ke N01 | 29/29 | 29/29 |

**Selisih panjang sambungan: 296,68 m (61,67%).** Pengurangan ini membandingkan panjang sambungan terpilih dengan seluruh kandidat, bukan penghematan kabel fisik yang sudah terpasang.

### SKENARIO PENGUJIAN GRAF DINAMIS

| ID | Skenario | Bobot akhir (m)* | Komponen | Akses N01 | Solusi |
|---|---|---:|---:|---|---|
| TC-01 | Kondisi normal | 184,42 | 1 | 29/29 | MST |
| TC-02 | Hapus R01 (non-MST) | 184,42 | 1 | 29/29 | MST |
| TC-03 | Hapus R03 (edge MST) | 193,30 | 1 | 29/29 | MST |
| TC-04 | Gangguan bertahap | 182,76 | 2 | 18/29 | MSF |
| TC-05 | Hapus R51 dan R52 | 165,40 | 2 | 18/29 | MSF |
| TC-06 | Hapus R05 dan R06 | 181,42 | 2 | 28/29 | MSF |
| TC-07 | Hapus seluruh edge | 0,00 | 29 | 1/29 | MSF |
| TC-08 | Reset dan bangun ulang | 184,42 | 1 | 29/29 | MST |

\*Kedua algoritma menghasilkan total bobot yang sama. Setiap kasus dimulai dari graf awal; TC-04 menggunakan penghapusan kumulatif.

Berdasarkan hasil tersimpan, **8/8 skenario lulus dan 80/80 pengujian otomatis lulus**. Lulus pada kondisi MSF berarti program menghasilkan forest yang benar, bukan seluruh perangkat berhasil dihubungkan kembali.

### BENCHMARKING KRUSKAL DAN DYNAMIC MST

Pengukuran berikut menggunakan median waktu komputasi dari 15 putaran × 30 pengulangan, dengan tiga warm-up. Animasi dan pencatatan jejak tidak disertakan dalam pengukuran.

| Kondisi | Kruskal (ms) | Dynamic MST (ms) | Speedup K/D |
|---|---:|---:|---:|
| MST awal | 0,040261 | 0,044147 | 0,91× |
| Hapus R01 | 0,040371 | 0,001983 | 20,36× |
| Hapus R03 | 0,039119 | 0,010341 | 3,78× |
| Hapus R51 | 0,039435 | 0,013250 | 2,98× |
| Hapus R52 | 0,038478 | 0,012694 | 3,03× |

Penghapusan dilakukan secara kumulatif. Speedup adalah waktu Kruskal dibagi waktu Dynamic MST; nilai lebih dari satu menunjukkan Dynamic MST lebih cepat pada pengujian tersebut.

### ANALISIS KRITIS — OVERKILL VS OPTIMAL

Dynamic MST tidak selalu lebih cepat. Pada penghapusan R01, pohon tidak berubah sehingga Dynamic MST tidak perlu memeriksa edge kandidat. Sebaliknya, pada TC-07 (penghapusan seluruh edge), satu eksekusi eksperimen mencatat Kruskal sebesar 0,029064 ms dan Dynamic MST sebesar 2,910179 ms. Dynamic MST melakukan 1.206 pemeriksaan edge selama pembaruan berurutan, sedangkan Kruskal langsung memproses graf akhir tanpa edge.

Temuan ini menunjukkan bahwa Kruskal tetap kompetitif pada graf kecil atau perubahan massal, sedangkan Dynamic MST bermanfaat ketika perubahan terbatas dan berulang. Angka TC-07 bukan median benchmark berulang, sehingga tidak dapat digeneralisasikan ke seluruh implementasi Dynamic MST.

**Bukti hasil:** [RINGKASAN SKENARIO](output/hasil_skenario.txt) · [EKSPERIMEN](output/experiments.csv) · [BENCHMARK](output/benchmark.csv) · [GRAF SINTETIS](output/synthetic.csv) · [PYTEST](output/pytest.txt) · [TRACE](output/traces/).

## CARA MENJALANKAN PROGRAM

### 1. PERSIAPAN LINGKUNGAN WINDOWS

Gunakan Python 3.11 atau 3.12. Buka PowerShell pada folder proyek `B5_TUBES_GRAPH` (atau folder hasil ekstraksi yang berisi `app.py`). Jalankan persiapan berikut satu kali:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. MENJALANKAN WEBSITE

```powershell
.\.venv\Scripts\python.exe app.py
```

Buka **[http://127.0.0.1:8000](http://127.0.0.1:8000)** di browser. Jika port 8000 digunakan, jalankan `app.py --port 8080` dengan interpreter yang sama dan buka port 8080. Tekan Ctrl+C untuk menghentikan server.

### 3. DEMONSTRASI SIMULASI

1. Klik **Bangun MST**, lalu **Selesaikan**. Kedua panel menunjukkan 184,42 m, 28 edge, dan akses N01 sebesar 29/29.
2. Masukkan **R01**, klik **Bakar edge**, lalu **Selesaikan**. Bobot tetap 184,42 m karena R01 bukan edge MST.
3. Masukkan **R03**, klik **Bakar edge**, lalu **Selesaikan**. Dynamic MST memilih R04 sebagai pengganti. Bobot kedua algoritma menjadi 193,30 m.
4. Klik **Reset graf**, lalu bangun kembali MST. Putuskan **R51, R52** dalam satu iterasi. Hasil berubah menjadi MSF sebesar 165,40 m, dengan dua komponen dan akses N01 sebesar 18/29.
5. Buka **Riwayat simulasi dan ekspor** untuk menyimpan hasil sesi sebelum melakukan reset berikutnya.

### 4. MENJALANKAN PENGUJIAN TERMINAL

```powershell
.\.venv\Scripts\python.exe uji_terminal.py
.\.venv\Scripts\python.exe -m pytest -q
```

Perintah pertama menjalankan TC-01 hingga TC-08 secara independen dan mengembalikan kode keluar 1 apabila hasil berbeda dari target. Perintah kedua menjalankan pengujian otomatis.

### 5. MENJALANKAN EKSPERIMEN DAN BENCHMARK

```powershell
.\.venv\Scripts\python.exe -m scripts.run_simulation --interactive
.\.venv\Scripts\python.exe -m scripts.run_simulation --plan
.\.venv\Scripts\python.exe -m scripts.run_simulation --case TC-05
.\.venv\Scripts\python.exe -m scripts.run_simulation --fail R01 R03 R51,R52 --export output/sesi.json
.\.venv\Scripts\python.exe -m scripts.run_experiments
.\.venv\Scripts\python.exe -m scripts.run_benchmark
.\.venv\Scripts\python.exe -m scripts.run_benchmark --synthetic --rounds 5 --batch 8
```

Mode `--fail` menggunakan spasi untuk memisahkan iterasi dan koma untuk mengelompokkan edge dalam satu iterasi. Hasil eksperimen disimpan di `output/`. Waktu komputasi dapat berbeda antarmesin dan pelaksanaan.

### 6. PENGUJIAN ANTARMUKA WEB (OPSIONAL)

Untuk memeriksa interaksi desktop dan ponsel secara otomatis, gunakan Playwright dan Chrome lokal:

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m scripts.check_web --chromium "C:\Program Files\Google\Chrome\Application\chrome.exe"
```

Sesuaikan lokasi Chrome jika berbeda pada komputer yang digunakan.

## STRUKTUR REPOSITORI

```text
B5_TUBES_GRAPH/                 # Folder proyek
├── algorithms/spanning_tree/  # Kruskal, Dynamic MST, Union-Find
├── cases/                     # Loader, YAML, CSV, skenario gangguan
├── core/                      # Model graf, bobot, simulasi, validasi
├── docs/                      # Dokumentasi, diagram, bukti sumber
├── output/                    # Hasil eksperimen dan benchmarking
├── scripts/                   # CLI dan eksperimen
├── static/                    # Antarmuka web dan aset lokal
├── tests/                     # Pengujian otomatis
├── tracer/                    # Pencatatan langkah algoritma
├── visualizer/                # Visualisasi graf
├── app.py                     # Server dashboard
├── uji_terminal.py            # Pengujian delapan skenario
├── requirements.txt           # Dependensi Python
└── README.md                  # Dokumentasi utama
```

### DOKUMENTASI PENDUKUNG

| Dokumen | Isi |
|---|---|
| [CASESS.md](CASESS.md) | Skenario dan target pengujian |
| [TUTORIAL.md](TUTORIAL.md) | Panduan dashboard, pembacaan graf, dan ekspor |
| [GLOSSARY.md](GLOSSARY.md) | Istilah, metrik, dan langkah algoritma |
| [PEMODELAN_GRAF_FINAL.md](docs/PEMODELAN_GRAF_FINAL.md) | Dasar historis pemodelan dan pembobotan |
| [PRESENTASI.md](docs/PRESENTASI.md) | Materi lima pilar tugas besar |
| [AUDIT.md](docs/AUDIT.md) | Audit implementasi dan matriks rubrik |
| [SUMBER.md](docs/bukti/SUMBER.md) | Sumber cuplikan bukti |

## KETERBATASAN DAN PENGEMBANGAN

Model menggunakan denah konseptual, estimasi skala, dan asumsi bahwa modul perangkat dapat meneruskan informasi. Gangguan hanya berupa penghapusan edge; kerusakan vertex, delay komunikasi, kapasitas kabel, dan kepatuhan instalasi alarm nyata belum dimodelkan. Dua sambungan antarlantai juga berada pada satu zona risiko konseptual.

Pengembangan selanjutnya dapat memprioritaskan pengukuran jalur kabel aktual, validasi topologi bersama pihak berkompeten, simulasi gangguan perangkat, serta pengujian keandalan dan skalabilitas pada jaringan yang lebih beragam.

> Simulator ini merupakan media pembelajaran teori graf, bukan rancangan instalasi proteksi kebakaran yang telah tersertifikasi. MST meminimalkan panjang sambungan terpilih, bukan menjamin keandalan atau keselamatan sistem alarm.

## REFERENSI

1. [detikNews — Kebakaran 28 Gudang di Kosambi Tangerang, 17 September 2026](https://news.detik.com/berita/d-8666588/kebakaran-28-gudang-di-kosambi-tangerang-dipicu-korslet-kerugian-rp-20-m).
2. [Waringin Warehouse — Kosambi Permai](https://waringinwarehouse.com/kosambi-permai/), spesifikasi gudang pembanding.
3. [SNI 03-3985-2000](https://dpkp.palangkaraya.go.id/wp-content/uploads/sites/51/2021/06/SNI-03-3985-2000.pdf), butir 12.2.7 sebagai konteks pengkabelan.
4. [Peraturan Menteri PU Nomor 26/PRT/M/2008](https://peraturan.bpk.go.id/Details/104475/permen-pupr-no-26prtm2008-tahun-2008), konteks proteksi kebakaran bangunan.
5. [Optimasi Kabel Jaringan WiFi Berbasis Minimum Spanning Tree di STKIP PGRI Situbondo](https://garuda.kemdiktisaintek.go.id/documents/detail/5465801), referensi penggunaan panjang kabel sebagai bobot MST.
6. [Template repositori tugas besar Matematika Diskrit Lanjut](https://github.com/trisgelar/matdis-tubes-2026).

## ANGGOTA KELOMPOK

**Kelompok 5B — D4 Teknik Informatika 2B**

| NIM | Nama |
|---|---|
| 251524034 | Alfina Azizah Anggrhaeni |
| 251524035 | Alia Ardani |
| 251524060 | Nazwa Rizqika Azzahra |
| 251524062 | Shahnaz Saskia Putri |

---

<p align="center"><strong>MATEMATIKA DISKRIT LANJUT · KELOMPOK 5B</strong><br>PEMODELAN GRAF · OPTIMASI · EKSPERIMEN</p>
