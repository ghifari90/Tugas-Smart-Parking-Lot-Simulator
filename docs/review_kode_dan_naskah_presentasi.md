# Review Kode & Naskah Presentasi

**Proyek:** Smart Parking Lot Simulator — Praktikum Struktur Data
**Diperbarui:** 24 November 2026

Dokumen ini dibagi dua bagian dan bisa dibaca terpisah:

- **Bagian 1 — Review kode:** hasil audit kriteria, catatan per anggota, dan temuan bug. Bisa dibagikan ke Albiriva, Anasya, dan Ghifari supaya tahu bagian masing-masing.
- **Bagian 2 — Naskah presentasi:** pembagian bicara, teks yang bisa dibacakan per slide, urutan demo, dan jawaban siap pakai kalau dosen bertanya.

---

# BAGIAN 1 — REVIEW KODE

## 1.1 Kesimpulan singkat

Secara umum proyek ini **sudah memenuhi kriteria** dan layak dikumpulkan. Kelima struktur data yang diminta tidak cuma didefinisikan, tapi benar-benar dipakai di alur program. Graph muncul di pesan masuk/keluar, Tree dipakai waktu cari slot kosong, Queue mengatur antrean, DLL menyimpan riwayat, dan Stack mengatur undo.

Ada satu bug penting yang dulu melanggar aturan undo, dan **sudah diperbaiki** di sesi ini. Detailnya ada di poin 1.5. Selain itu ada beberapa catatan perbaikan ringan yang tidak menghalangi pengumpulan.

## 1.2 Checklist kriteria

| Kriteria | Status | Keterangan |
|---|---|---|
| Python CLI murni, tanpa GUI/web/API/database | Lulus | Sesuai kesepakatan |
| Queue, DLL, Stack, Graph, Tree pakai class/node sendiri | Lulus | Ada `QueueNode`, `DoublyNode`, `StackNode`, `TreeNode` |
| 2–3 zona, 10–20 slot | Lulus | 3 zona, 15 slot |
| Data awal A01–A05 motor, B01–B05 mobil, C01–C03 motor, C04–C05 mobil | Lulus | Persis sesuai ketentuan |
| Validasi input, data kosong/tidak ditemukan, menu kembali & keluar | Lulus | Semua ada |
| Kategori slot ketat | Lulus | Motor tidak pernah dapat slot mobil |
| Tarif motor Rp2.000/jam, mobil Rp5.000/jam, dibulatkan min. 1 jam | Lulus | `ceil()` + `max(1, ...)` |
| Plat 3–12 karakter A-Z/0-9, minimal 1 huruf dan 1 angka | Lulus | `!!!`, `123`, `ABC` ditolak dan teruji |
| Graph dipakai saat masuk & keluar, BFS ≠ DFS, gerbang dua arah | Lulus | `KELUAR -> B -> MASUK` terbukti ada |
| Tree node menyimpan objek `Slot`, dipakai `find_available_slot()` | Lulus | Bukan hiasan |
| DLL memberi keterangan di ujung riwayat | Lulus dengan catatan | Pesannya di `main.py`, bukan di kelas `ParkingHistory` |
| README ditulis naturally, tanpa teks generik | Lulus | Sudah direvisi |
| Siap GitHub: `.gitignore` | Lulus dengan catatan | File sudah ada, repo belum di-`git init` |
| Animasi mobil keluar dari slot lalu menyusuri jalur | Lulus | Menu 11, emoji dengan fallback `>>` |

## 1.3 Review per anggota

### Albiriva — model data & struktur bawaan

**File:** `models/data_model.py`, `models/node.py`, bagian List/Dict/Set di `services/parking_service.py`

**Yang sudah bagus:**
- `validasi_plat()` terpusat. Spasi dibuang, huruf disamakan, lalu dicek panjang, karakter, minimal satu huruf, dan minimal satu angka. Tidak ada validasi yang tersebar di banyak tempat.
- `Vehicle.__post_init__` menolak objek kendaraan invalid sejak dibuat, jadi data rusak tidak bisa masuk ke sistem.
- `Slot.tempati()` dan `Slot.bebaskan()` menjaga invariant slot satu penghuni.
- Keputusan memakai **Dictionary dan Set sekaligus** masuk akal: Dict menyimpan detail kendaraan, Set hanya penjaga duplikat. Keduanya dicek bareng di `laporan_konsistensi()`.
- `format_rupiah()` sederhana dan aman (`Rp5.000`).

**Catatan:**
- `Transaction.durasi_menit` membulatkan ke bawah sampai menit, sementara tarif membulatkan ke atas per jam. Tidak salah, tapi pembaca bisa sebentar bingung melihat "durasi 70 menit → tarif Rp4.000". Cukup ditambahkan satu kalimat penjelas di README atau docstring.
- `models/node.py` dipakai semua struktur, tapi tidak ada label pemilik di docstring-nya. Boleh ditambahkan "Node bersama" supaya tidak terkesan tak bertuan.

### Anasya — Queue, DLL, dan alur masuk/keluar

**File:** `structures/queue.py`, `structures/doubly_linked_list.py`, `register_entry()`, `register_exit()`, `process_waiting_queue()` di `services/parking_service.py`

**Yang sudah bagus:**
- `WaitingQueue` pakai `head` dan `tail`, jadi `enqueue()` dan `dequeue()` O(1). `contains_plate()` mencegah plat yang sama masuk antrean dua kali.
- Aturan FIFO dijaga dengan benar: kalau kendaraan terdepan belum dapat slot, yang belakang tidak diproses.
- Alur keluar urut: tutup transaksi → bebaskan slot → hapus dari Dict dan Set → proses antrean.
- `ParkingHistory` punya `prev`, `next`, kursor `current`, dan dua pengecek batas. Navigasi riwayat terasa jelas di menu 7.

**Catatan:**
- `previous()` dan `next()` di kelas DLL **diam saja** kalau sudah di ujung. Pesan "Sudah berada di transaksi terlama/terbaru" dihasilkan oleh `main.py` lewat `bisa_sebelumnya()` / `bisa_berikutnya()`. Kalau dosen memanggil kelas DLL langsung, keterangannya tidak muncul. Kalau mau lebih aman, DLL bisa mengembalikan status `(data, pesan)` atau menu memanggil pengecek batas sebelum aksi — yang sekarang sudah dilakukan, jadi ini lebih ke preferensi.
- `contains_plate()` membaca seluruh antrean lewat `to_list()` sehingga O(n). Untuk 15 slot ini tidak masalah.

### Ghifari — Graph, Stack, Tree, laporan, animasi, integrasi

**File:** `structures/graph.py`, `structures/stack.py`, `structures/tree.py`, `models/layout.py`, `services/report_service.py`, `services/animasi_service.py`, `main.py`, `tests/test_simulasi.py`

**Yang sudah bagus:**
- Graph jujur soal representasinya: adjacency list memakai `dict`, tapi seluruh logika vertex, edge, BFS, dan DFS ditulis sendiri. Docstring-nya tidak mengklaim sebaliknya.
- BFS dan DFS sengaja dibedakan. DFS menandai vertex saat **dipop**, bukan saat didorong, supaya cabang `C -> B` tidak terlewat. Hasilnya terbukti beda: BFS `MASUK -> B -> KELUAR`, DFS `MASUK -> A -> C -> B -> KELUAR`.
- Tree benar-benar dipakai `find_available_slot()`. Node terakhir menyimpan objek `Slot` asli, dan `render()` memakai sumber data yang sama dengan denah.
- `ReportService` memisahkan format tampilan dari logika, sehingga `parking_service.py` tidak penuh `print`.
- Animasi sudah sesuai ekspektasi: slot berubah kosong dulu, lalu marker mobil berpindah zona. Fallback `>>` juga bagus untuk terminal yang tidak mendukung emoji.
- Tes mencakup kondisi tepi, bukan cuma jalur normal.

**Catatan:**
- Beban kerja paling besar, sekitar 650+ baris kalau `main.py` dan tests ikut dihitung. Kalau ingin pembagian lebih seimbang, `tests/test_simulasi.py` bisa diserahkan ke Albiriva, dan `utils/input_helper.py` plus sebagian wiring `main.py` ke Anasya. Ini bukan soal benar/salah, cuma soal keadilan kelompok.
- `ReportService.tampilkan_simulasi()` masih menyimpan cabang `animasi=True` yang sekarang sudah tidak dipakai karena animasi pindah ke `AnimasiParkir`. Bisa dibersihkan kalau mau rapi.
- Bug undo yang ditemukan ada di integrasi `register_exit()` — wilayah Stack/audit Ghifari bertemu alur keluar Anasya. Sudah diperbaiki.

## 1.4 Daftar temuan dan statusnya

| No | Temuan | Prioritas | Status |
|---|---|---|---|
| 1 | Undo masih diizinkan setelah kendaraan keluar jika antrean ikut terproses | Tinggi | **Sudah diperbaiki** |
| 2 | `undo_last_change()` me-`pop()` snapshot sebelum validasi, sehingga catatan audit hilang kalau validasi gagal | Sedang | **Sudah diperbaiki** |
| 3 | Pesan batas previous/next ada di CLI, bukan di kelas DLL | Rendah | Rekomendasi |
| 4 | Dokumen klaim semua invariant dicek di `laporan_konsistensi()`, padahal baru 3 yang dicek | Rendah | Rekomendasi |
| 5 | `tampilkan_simulasi()` punya cabang animasi yang sudah tidak terpakai | Rendah | Rekomendasi |
| 6 | Belum ada `git init` / commit | Rendah | Rekomendasi sebelum upload |

## 1.5 Detail bug undo (sudah diperbaiki)

**Gejala.** Kalau 8 slot motor penuh, ada kendaraan di antrean, lalu salah satu motor keluar, antrean diproses otomatis. Setelah itu tombol undo masih bisa membatalkan kendaraan yang baru saja keluar dari antrean. Ini melanggar aturan: kalau transaksi sudah tercatat, undo tidak boleh.

**Penyebab.** Di `register_exit()`, snapshot `KELUAR` di-push ke Stack **sebelum** `process_waiting_queue()` dipanggil. Fungsi antrean memanggil `_assign()`, yang mendorong snapshot `MASUK` baru. Akibatnya snapshot `MASUK` itulah yang jadi paling atas, dan `undo_last_change()` mengira perubahan terakhir masih berupa `MASUK`.

**Bukti sebelum perbaikan:**

```text
lanjutan: ['M009 berhasil menempati A01 (A/MOTOR). ...']
audit top: SlotSnapshot(aksi='MASUK', ..., keterangan='Dari antrean')
undo    : {'ok': True, 'pesan': 'Undo berhasil: M009 dibatalkan, A01 kembali kosong.'}
```

**Perbaikan.** Di `services/parking_service.py`:

1. Slot dibebaskan, lalu `lanjutan = self.process_waiting_queue()` dipanggil lebih dulu.
2. Snapshot `KELUAR` di-push **paling terakhir**, supaya selalu menutup snapshot `MASUK` dari antrean.
3. Di `undo_last_change()`, `self.audit.pop()` dipindah ke setelah validasi slot. Kalau validasi gagal, catatan audit tetap tersimpan.

**Bukti sesudah perbaikan:**

```text
lanjutan: ['M009 berhasil menempati A01 (A/MOTOR). ...']
audit top: KELUAR
undo    : {'ok': False, 'pesan': 'Perubahan terakhir adalah KELUAR dan sudah memicu transaksi; undo tidak diizinkan.'}
M009 masih aktif? True
```

**Tes regresi.** Skenario 17 di `tests/test_simulasi.py` mengecek tiga hal sekaligus: audit top harus `KELUAR`, undo harus gagal, dan kendaraan antrean harus tetap aktif.

**Catatan lanjutan.** Celah terkait sudah ditutup: undo pada snapshot bertanda `"Dari antrean"` sekarang ditolak (kendaraan itu sudah keluar dari antrean, jadi kalau di-undo dia hilang), dan slot yang bebas karena undo langsung ditawarkan ke antrean. Lihat skenario 20 dan 21.

## 1.6 Cara cek cepat

```powershell
cd mini_project
uv run python tests/test_simulasi.py
```

Hasil terakhir: **SEMUA 18 SKENARIO LULUS** (17 assertion + 1 tampilan contoh).

Kalau `python` sudah masuk PATH, `python tests/test_simulasi.py` juga boleh.

---

# BAGIAN 2 — NASKAH PRESENTASI

## 2.1 Pembagian bicara

| Presenter | Bagian | Perkiraan |
|---|---|---|
| Albiriva | Slide 1–4: judul, masalah, struktur folder, model data | ±2,5 menit |
| Anasya | Slide 5–6: antrean, riwayat, alur masuk/keluar | ±2 menit |
| Ghifari | Slide 7–11: Stack, Graph, Tree, demo, animasi, pengujian | ±4 menit |
| Ghifari | Slide 12: penutup + Q&A | ±1 menit |

Total ±9–10 menit tanpa demo panjang. Kalau dosen memberi waktu lebih singkat, slide 10 (demo) bisa dipangkas.

## 2.2 Run of show

| Slide | Judul | Presenter |
|---|---|---|
| 1 | Judul & kenapa CLI | Albiriva |
| 2 | Masalah dan tujuan | Albiriva |
| 3 | Struktur folder | Albiriva |
| 4 | Array List, Dictionary, Set | Albiriva |
| 5 | Queue & alur masuk-keluar | Anasya |
| 6 | Doubly Linked List & riwayat | Anasya |
| 7 | Stack, audit, dan undo | Ghifari |
| 8 | Graph: BFS vs DFS | Ghifari |
| 9 | Tree pencarian slot | Ghifari |
| 10 | Demo langsung | Bergantian |
| 11 | Simulasi arah & animasi | Ghifari |
| 12 | Pengujian & penutup | Ghifari |

## 2.3 Naskah per slide

Teks di dalam tanda kutip bisa dibacakan hampir apa adanya. Kalau sudah hafal, boleh diparafrasa.

### Slide 1 — Judul & kenapa CLI

> "Selamat pagi Bapak/Ibu dan teman-teman. Kami mau mempresentasikan mini project Struktur Data kami yang berjudul **Smart Parking Lot Simulator**. Jadi ini simulator parkir yang berjalan di terminal. Kami sengaja memilih CLI, bukan GUI, karena fokus tugas kami memang struktur datanya. Dengan CLI, alur datanya kelihatan langsung: kendaraan masuk, dapat slot, antre, keluar, dan dihitung tarifnya."

### Slide 2 — Masalah dan tujuan

> "Masalahnya begini. Area parkir punya tiga zona dengan aturan yang berbeda. Motor cuma boleh menempati slot motor, mobil cuma boleh slot mobil. Kalau slot penuh, kendaraan harus menunggu dan dilayani sesuai urutan datang. Waktu keluar, durasinya dihitung, tarifnya dibulatkan, lalu transaksinya dicatat. Tujuan kami adalah bikin program yang bisa menyimulasikan semua itu sekaligus menunjukkan struktur data yang dipakai di setiap tahap."

### Slide 3 — Struktur folder

> "Kode kami bagi per folder supaya gampang dibaca. Folder `models` berisi data seperti Slot, Zona, Kendaraan, dan Transaksi. Folder `structures` berisi struktur data yang kami tulis sendiri: Queue, Doubly Linked List, Stack, Graph, dan Tree. Folder `services` berisi aturan parkir dan format laporan. `utils` untuk baca input, `tests` untuk bukti pengujian, dan `docs` untuk rancangan serta diagram. Pembagian ini juga bikin tiap orang jelas tanggung jawabnya."

### Slide 4 — Array List, Dictionary, Set

> "Bagian saya di model data. Lima belas slot kami simpan di Array List karena jumlahnya kecil dan urutannya penting buat denah. Kendaraan yang sedang aktif kami simpan di Dictionary dengan plat sebagai kunci, jadi waktu menu cari kendaraan, tinggal ambil langsung, kompleksitasnya O(1). Di samping itu kami juga pakai Set berisi plat aktif. Fungsinya bukan duplikat detail, tapi menjaga supaya plat yang sama tidak masuk dua kali. Jadi kalau Dictionary dan Set isinya tidak sama, laporan konsistensi akan bilang tidak konsisten."

> "Validasi plat juga saya taruh di satu fungsi. Spasi dibuang, huruf disamakan, lalu harus 3 sampai 12 karakter A-Z atau angka, dan harus ada minimal satu huruf serta satu angka. Jadi plat seperti `!!!`, `123`, atau `ABC` langsung ditolak."

### Slide 5 — Queue & alur masuk-keluar

> "Saya mengerjakan Queue dan alur masuk-keluar. Queue-nya pakai node sendiri dengan penunjuk `head` dan `tail`, jadi menambah dan mengambil data di depan itu O(1). Aturannya FIFO: siapa datang duluan, dapat slot duluan. Kalau semua slot penuh, kendaraan masuk antrean. Saat ada kendaraan keluar, antrean diproses otomatis. Yang paling depan dicek dulu; kalau dia belum dapat slot, yang belakang tidak boleh menyalip."

> "Waktu masuk, program validasi plat, cek duplikat, lalu minta Tree mencari slot kosong sesuai kategori. Waktu keluar, transaksi ditutup, tarif dihitung, slot dibebaskan, lalu antrean diproses. Urutan ini kami jaga supaya jumlah slot kosong, kendaraan aktif, dan plat di Set selalu sinkron."

### Slide 6 — Doubly Linked List & riwayat

> "Riwayat transaksi kami simpan di Doubly Linked List. Alasannya, di menu riwayat operator bisa mundur dan maju dari transaksi yang sedang dilihat. Tiap node punya penunjuk ke sebelumnya dan ke berikutnya. Ada kursor `current` yang bisa di-reset ke transaksi terbaru. Kalau kursor sudah di transaksi terlama dan tombol previous ditekan, program bilang 'Sudah berada di transaksi terlama', jadi tidak diam saja. Begitu juga sebaliknya."

### Slide 7 — Stack, audit, dan undo

> "Saya pegang Stack untuk audit. Setiap kali status slot berubah, kami simpan sebuah snapshot berisi aksi, kode slot, plat sebelum dan sesudah, serta waktu. Karena Stack itu LIFO, yang paling atas selalu perubahan terakhir. Undo sengaja kami batasi hanya untuk perubahan `MASUK` yang belum memicu transaksi. Begitu kendaraan keluar dan tarif tercatat, undo ditolak karena kalau dibatalkan, riwayat dan kondisi slot jadi tidak sinkron."

> "Di bagian ini kami sempat menemukan bug. Waktu ada kendaraan antrean yang langsung dapat slot saat proses keluar, snapshot `MASUK`-nya naik ke puncak Stack, jadi undo salah mengizinkan pembatalan. Kami perbaiki dengan memastikan snapshot `KELUAR` di-push paling terakhir, setelah antrean selesai diproses. Sekarang ada tes khusus untuk kasus ini, jadi bug yang sama tidak bakal muncul lagi."

### Slide 8 — Graph: BFS vs DFS

> "Graph kami pakai beneran, bukan cuma gambar. Ada lima vertex: MASUK, A, B, C, dan KELUAR. Semua edge dua arah, makanya rute dari KELUAR kembali ke MASUK juga ada. Saat kendaraan masuk, program menghitung rute terpendek dari MASUK ke zona tujuannya pakai BFS. Saat keluar, dihitung dari zona ke KELUAR."

> "BFS dan DFS sengaja kami bedakan. BFS menghasilkan MASUK ke B ke KELUAR, tiga vertex. DFS menghasilkan MASUK ke A ke C ke B ke KELUAR, lima vertex. Supaya hasilnya benar-benar beda, DFS menandai vertex sebagai dikunjungi saat vertex itu diambil dari Stack, bukan saat didorong. Kalau ditandai saat didorong, cabang C ke B bakal terlewat karena B sudah lebih dulu dikunjungi dari MASUK."

### Slide 9 — Tree pencarian slot

> "Tree juga bukan hiasan. Hierarkinya: SMART PARKING, lalu zona, lalu kategori, lalu slot. Node paling bawah menyimpan objek Slot asli, bukan cuma string kode. Jadi waktu fungsi `find_available_slot()` dipanggil, program benar-benar turun dari root lewat cabang zona dan kategori, lalu memeriksa node slot satu per satu sampai ketemu yang kosong. Tree yang sama juga dipakai buat nampilin status di denah, jadi sumber datanya satu."

### Slide 10 — Demo langsung

> "Selanjutnya kami coba demo singkat. Kami mulai dari denah, lalu daftarkan satu kendaraan, cari platnya, bandingkan BFS dan DFS, terakhir lihat animasi arahnya."

**Urutan input yang bisa diketik:**

```text
1                 -> lihat denah + hierarki tree + jalur zona
[Enter]           -> jeda
2                 -> kendaraan masuk
b 123             -> plat dengan spasi dan huruf kecil
1                 -> MOTOR
3                 -> cari kendaraan aktif
 b 123            -> spasi dibuang, tetap ketemu
9                 -> jalur antar zona
MASUK             -> dari vertex
KELUAR            -> ke vertex
1                 -> BFS
9                 -> ulang
MASUK             -> dari vertex
KELUAR            -> ke vertex
2                 -> DFS
11                -> simulasi arah
1                 -> pilih kendaraan aktif
1                 -> pilih kendaraan pertama
y                 -> pakai animasi mobil
0                 -> keluar
```

**Yang perlu ditunjukkan saat demo:**
- Plat `b 123` berubah jadi `B123` dan dapat A01.
- Di menu 3, rute keluar ikut tampil: `A -> C -> B -> KELUAR`.
- BFS dan DFS menghasilkan jalur yang berbeda.
- Di animasi, slot A01 berubah kosong dulu, lalu marker mobil lewat A, C, B, sampai KELUAR.

**Demo tambahan kalau ada waktu** — anti-bug undo:

```text
2, M001, 1   ... ulang sampai M008   -> 8 slot motor penuh
2, M009, 1                          -> masuk antrean
4                                   -> lihat antrean
6, M001                             -> keluar, M009 otomatis dapat A01
8, y                                -> undo harus DITOLAK
```

### Slide 11 — Simulasi arah & animasi

> "Menu terakhir yang kami tambahkan adalah simulasi arah. Awalnya kami cuma menampilkan daftar langkah berupa teks, tapi menurut kami kurang terasa seperti mobil bergerak. Jadi kami bikin animasi kecil: mobil masih terlihat di slot bersama platnya, lalu slot berubah kosong, lalu penanda mobil berpindah dari zona ke zona sampai ke gerbang."

> "Arah kiri dan kanan tidak kami tulis manual untuk tiap rute. Kami punya peta koordinat di `models/layout.py`, lalu fungsi `arah()` membandingkan koordinat dua vertex. Jadi kalau graph diubah, petunjuk arahnya ikut berubah. Emoji mobil juga punya cadangan: kalau terminal tidak mendukung, otomatis diganti tanda `>>` supaya tidak error."

### Slide 12 — Pengujian & penutup

> "Untuk pengujian, kami punya 17 skenario assertion ditambah satu tampilan contoh, semuanya lulus. Yang diuji bukan cuma jalur normal, tapi juga plat tidak valid, kategori salah, antrean FIFO, pembulatan tarif, gerbang dua arah, Tree dipakai beneran, dan kasus undo yang tadi kami perbaiki."

> "Kesimpulannya, kelima struktur data yang diminta benar-benar berperan di alur program: Array List, Dictionary, dan Set di model data; Queue dan Doubly Linked List di antrean serta riwayat; Stack, Graph, dan Tree di audit, rute, dan pencarian slot. Data memang belum disimpan ke file, sesuai kesepakatan kelompok, jadi semua hilang kalau program ditutup. Itu memang batasan yang kami terima."

> "Sekian presentasi dari kami. Terima kasih, dan kami siap kalau ada pertanyaan."

## 2.4 Jawaban siap pakai kalau ditanya

**"Kenapa pakai Set kalau Dictionary juga bisa cek duplikat?"**
Karena kami sengaja memisahkan peran. Dictionary menyimpan detail kendaraan seperti slot dan jam masuk. Set hanya berisi plat aktif sebagai penjaga keanggotaan. Keduanya dicek bareng di laporan konsistensi, jadi kalau salah satu tidak sinkron, langsung kelihatan.

**"Apakah Tree benar-benar dipakai atau cuma untuk gambar?"**
Dipakai beneran. `find_available_slot()` memanggil `cari_slot_kosong()` yang turun dari root ke zona, ke kategori, lalu ke node slot. Node terakhir menyimpan objek Slot asli. Denah di menu 1 memakai objek yang sama.

**"BFS pakai Queue apa?"**
Pakai `WaitingQueue` buatan kami sendiri (`enqueue`, `dequeue`, `is_empty`), sama dengan Queue antrean kendaraan. Panduan melarang `collections.deque`, jadi tidak dipakai di mana pun. Skenario 18 di tes mengecek tidak ada import `collections`, `queue`, `heapq`, atau `networkx`.

**"Kalau mobil di depan antrean buntu, motor di belakangnya ikut nunggu?"**
Tidak. Antrean dibuat satu per kategori, jadi mobil yang buntu tidak menahan motor. Pendatang baru juga tidak bisa melompat, karena selama antrean sebuah kategori berisi, slot kategori itu pasti penuh dan pendatang baru ikut antre.

**"Kenapa undo setelah keluar tidak boleh?"**
Karena tarif sudah dihitung dan transaksi sudah masuk riwayat. Kalau perubahan `MASUK`-nya dibatalkan setelah itu, isi slot dan isi riwayat jadi bertentangan. Makanya Stack kami jaga supaya snapshot `KELUAR` selalu jadi yang paling atas setelah proses keluar selesai.

**"Kalau graph diubah, petunjuk arahnya ikut berubah?"**
Iya. Arah dihitung dari koordinat di `models/layout.py`, bukan dari teks yang di-hardcode per rute.

**"Data disimpan di mana?"**
Sementara di memori saja. Belum ada JSON/CSV, sesuai kesepakatan kelompok. Jadi kalau program ditutup, data hilang.

**"Kenapa di tes muncul `>>`, bukan emoji?"**
Karena konsol pengujian memakai encoding cp1252 yang tidak mendukung emoji. Program otomatis memakai `>>` sebagai cadangan. Di terminal UTF-8, emoji 🚗 tampil normal.

## 2.5 Tips sebelum presentasi

- Jalankan dengan `uv run python main.py` kalau `python` belum masuk PATH.
- Kalau emoji tidak tampil, jalankan `chcp 65001` dulu di Command Prompt.
- Tiap akhir menu ada `Tekan Enter untuk melanjutkan...` — jangan lupa ditekan supaya layar tidak diam.
- Latih urutan demo sekali sebelum presentasi, terutama transisi menu 9 ke menu 11.
- Kalau waktu mepet, lewati demo antrean dan langsung tunjuk hasil tes saja.
- Saat menjelaskan bug undo, tunjukkan baris di `register_exit()` bahwa snapshot `KELUAR` di-push setelah `process_waiting_queue()`. Ini poin yang paling sering bikin dosen tertarik.
