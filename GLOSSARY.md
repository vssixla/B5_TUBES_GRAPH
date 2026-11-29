# Membaca hasil dan trace

| Istilah / field | Makna |
|---|---|
| MST, MSF | Pohon rentang minimum pada graf terhubung, atau gabungan pohon minimum pada setiap komponen. Vertex yang terisolasi tetap tercatat. |
| Iterasi | Satu batch gangguan. Baseline berada pada iterasi 0. Setiap batch memeriksa semua ID sebelum state berubah. |
| `step`, `event_type`, `mutations` | Urutan lokal suatu solver dalam satu snapshot, jenis operasi, dan perubahan kuantitatif. |
| `INITIALIZE` | Awal pengurutan semua kabel aktif pada perhitungan penuh. |
| `EVALUATE` | Satu kabel diperiksa oleh solver. Pada Dynamic MST, `crosses_cut` menunjukkan apakah kabel melintasi cut. |
| `EDGE_ADDED`, `CYCLE_REJECTED` | Union berhasil dan kabel dipilih, atau kedua endpoint sudah berada dalam komponen yang sama. |
| `EDGE_REMOVED`, `TREE_RETAINED` | Edge hilang. Penghapusan edge nonpohon mempertahankan forest. |
| `CUT` | Edge pohon hilang. Daftar `side` berisi vertex yang ditemukan dari satu endpoint dalam forest tersisa. |
| `REPLACEMENT`, `NO_REPLACEMENT` | Kabel aktif teringan yang melintasi cut dipilih, atau kedua bagian kini terpisah. |
| `FINISH` | Ringkasan jumlah kabel, komponen dan panjang akhir. |
| `weight_cm`, `total_cm`, `total_m` | Panjang kabel tunggal dalam cm di model Python, jumlah panjang dalam cm, dan konversi ke m. Dalam YAML `topology.edges[].weight` juga dalam cm. |
| `edge_checks` | Kruskal memeriksa kabel terurut untuk union. Dynamic update memeriksa kabel aktif untuk uji cut. Pengecekan keanggotaan edge yang dihapus dicatat terpisah lewat event. |
| `union_attempts`, `vertices_visited` | Percobaan union Kruskal dan kunjungan vertex saat Dynamic MST mencari sisi cut. Keduanya menghitung pekerjaan berbeda. |
| `trace_steps_separate_run` | Banyak event semantik pada eksekusi yang dilacak secara terpisah dari benchmark. |
| `computation_ms`, `median_ms` | Satu pengukuran solver dengan trace pada sesi, dan median benchmark tanpa trace. Keduanya mengecualikan HTTP, validasi, render, audio dan animasi. |
| `speedup` | Median Kruskal dibagi median Dynamic MST pada event yang sama. Nilai di atas 1 berarti Dynamic MST lebih cepat pada pengukuran itu. |
| `optimal`, `connected` | Sertifikat minimalitas forest lulus, dan semua vertex dapat terhubung dalam satu pohon. Graf terputus dapat mempunyai MSF yang optimal. |
