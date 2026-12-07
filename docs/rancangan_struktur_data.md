# Rancangan Struktur Data

## Ringkasan pemilihan

| Struktur | Dipakai untuk | Alasan | Operasi utama | Yang kerjain |
|---|---|---|---|---|
| Array List (`list[Slot]`) | Daftar 15 slot & slot per zona | Jumlahnya kecil, scanning linear gampang. Dipakai buat denah dan hitung kosong/terisi | `find_available_slot()` dulu dipakai di sini, sekarang lewat Tree; List tetap dipakai `slot_kosong()`, `tambah_slot()` | Albiriva |
| Dictionary (`dict[plat, Vehicle]`) | Kendaraan aktif | Cari berdasarkan plat O(1), cocok buat menu "Cari kendaraan aktif" | `cari_kendaraan_aktif()`, `register_entry()`, `register_exit()` | Albiriva |
| Set (`set[plat]`) | Plat kendaraan di area | Jaga supaya plat aktif ga dobel. Cek keanggotaan O(1) | `add`, `discard`, `in` | Albiriva |
| Doubly Linked List | Riwayat transaksi | Riwayat perlu bisa mundur/maju dari posisi sekarang | `append()`, `previous()`, `next()`, `bisa_sebelumnya()`, `bisa_berikutnya()` | Anasya |
| Queue (FIFO) | Kendaraan nunggu slot | Aturan parkirnya memang siapa datang duluan yang dilayani duluan | `enqueue()`, `dequeue()`, `front()`, `rear()`, `contains_plate()` | Anasya |
| Stack (LIFO) | Audit perubahan slot | Perubahan terakhir yang paling relevan buat dibatalkan | `push()`, `pop()`, `peek()` | Ghifari |
| Graph (adjacency list) | Jalur Masuk/A/B/C/Keluar | Dua fungsi nyata: rute masuk saat daftar kendaraan, rute keluar saat kendaraan keluar. BFS buat jalur terpendek, DFS buat perbandingan | `add_zone()`, `add_path()`, `bfs()`, `dfs()` | Ghifari |
| Tree | Hierarki Zona → Kategori → Slot | Bukan hiasan. Node slot nyimpen objek Slot asli, jadi `cari_slot_kosong()` beneran nurunin tree buat cari slot | `insert_path(..., data=slot)`, `cari_slot_kosong()`, `render()` | Ghifari |

Catatan: Dictionary dan Set sengaja dua-duanya dipakai. Dict nyimpen detail kendaraan, Set jadi penjaga duplikat. Keduanya dicek bareng di `laporan_konsistensi()`.

## Detail implementasi

### 1. Array List slot
`ParkingService.slots` berisi semua `Slot`. Tiap `Zone` juga punya list sendiri buat denah. List dipakai buat:
- nampilin denah per zona,
- ngitung `kosong + terisi == total`,
- ngecek jumlah slot per zona sama dengan total Array List.

Pencarian slot kosong sekarang lewat Tree (lihat poin 7), supaya Tree ga cuma jadi gambar.

### 2. Dictionary + Set kendaraan aktif
- `active[plat] -> Vehicle` isinya `slot_code` dan `jam_masuk`.
- `active_plates` berisi plat yang sama.

Dua-duanya diisi bareng pas masuk, dan dihapus bareng pas keluar/undo. Menu 3 ("Cari kendaraan aktif") mengambil langsung dari Dictionary, jadi kegunaannya kelihatan di program.

Validasi plat ada di `validasi_plat()`: spasi dibuang, huruf disamakan, lalu harus 3–12 karakter A-Z/0-9, minimal satu huruf dan satu angka. Jadi `!!!`, `123`, atau `ABC` ditolak.

### 3. Doubly Linked List riwayat
`ParkingHistory` pakai `DoublyNode` (ada `prev` dan `next`). Kursor `current` bisa digeser. Menu 7 manggil `reset_cursor()` dulu supaya mulai dari transaksi terbaru.

Dulu kalau `previous()` dipencet di transaksi terlama, program diam saja. Sekarang ada `bisa_sebelumnya()` dan `bisa_berikutnya()`, jadi menu bisa bilang "Sudah berada di transaksi terlama/terbaru."

### 4. Queue antrean
`WaitingQueue` pakai `QueueNode` dengan `head` dan `tail`, jadi enqueue/dequeue O(1). Isian antrean tuple `(plat, kategori)`. Ada `contains_plate()` biar plat yang udah nunggu ga masuk antrean dua kali. Ada satu antrean per kategori (`self.waiting` berupa dictionary `MOTOR` dan `MOBIL`). Pas ada slot kosong, yang depan diproses duluan; kalau dia belum dapat slot, yang belakang di antrean yang sama ga boleh nyalip. Antrean dipisah per kategori supaya mobil yang buntu ga nahan motor, dan pendatang baru ga bisa melompat: selama antrean kategori itu ada isinya, slot kategori itu pasti penuh, jadi pendatang baru ikut antre. BFS di graph juga pakai `WaitingQueue` ini, bukan `collections.deque`.

### 5. Stack audit/undo
`AuditStack` pakai `StackNode` dengan pointer `top`. Tiap perubahan slot nendorong `SlotSnapshot` (aksi, kode slot, plat sebelum/sesudah, waktu).

Undo sengaja dibatasi cuma buat snapshot `MASUK` yang ada di puncak. Begitu kendaraan keluar, tarif dihitung dan transaksi masuk riwayat — kalau di-undo, riwayatnya bakal rusak. Sesuai ketentuan: undo cuma buat perubahan yang belum memicu transaksi lanjutan.

Urutan di `register_exit()` penting: slot dibebaskan dulu, antrean diproses, **baru** snapshot `KELUAR` di-push paling terakhir. Kalau snapshot `KELUAR` di-push sebelum antrean diproses, snapshot `MASUK` dari kendaraan antrean bisa naik ke puncak dan undo jadi salah mengizinkan pembatalan. Bug ini sudah ketutup skenario 17 di `tests/test_simulasi.py`.

Dua aturan tambahan: undo ditolak kalau snapshot teratas berketerangan `Dari antrean` (kendaraan itu sudah keluar dari antrean, jadi kalau di-undo dia hilang dari sistem), dan setelah undo berhasil slot yang bebas langsung ditawarkan ke antrean (`process_waiting_queue()`). Keduanya ada di skenario 20 dan 21.

### 6. Graph jalur
Adjacency list berisi vertex `MASUK, A, B, C, KELUAR`. Edge:

```text
A -- C
MASUK -- A
MASUK -- B
C -- B
B -- KELUAR
```

Semua edge dua arah, makanya rute `KELUAR -> B -> MASUK` juga ada.

Graph dipakai di alur utama:
- `register_entry()` / `_assign()` nambahin teks `Jalur masuk: ...` hasil `bfs("MASUK", zona)`.
- `register_exit()` nambahin `Jalur keluar: ...` hasil `bfs(zona, "KELUAR")`.
- `ReportService.jalur_zona()` nampilin rute masuk dan keluar tiap zona.
- Menu 9 bisa bandingin BFS dan DFS.

BFS dan DFS sengaja kasih hasil beda:

```text
BFS: MASUK -> B -> KELUAR              (3 vertex, terpendek)
DFS: MASUK -> A -> C -> B -> KELUAR    (5 vertex, nurutin cabang dalam)
```

DFS nandain vertex "dikunjungi" pas **dipop**, bukan pas didorong. Kalau pas didorong, cabang `C -> B` bakal kelewat karena `B` sudah duluan dikunjungi dari `MASUK`, jadi hasilnya bakal sama kayak BFS.

### 7. Tree bukan hiasan
Waktu inisialisasi, tiap slot didaftarin:

```python
self.tree.insert_path([kode, kategori, kode_slot], data=slot)
```

Node terakhir nyimpen objek `Slot` asli. `cari_slot_kosong(kategori)` turun dari root ke zona, lalu ke kategori, lalu cek node slot satu per satu sampai ketemu yang kosong. Fungsi inilah yang dipanggil `find_available_slot()`.

`render()` juga ikut nampilin status, misalnya `A01 [TERISI B123]` atau `A03 [KOSONG]`, jadi denah dan pencarian pakai sumber data yang sama.

### 8. Peta koordinat untuk arah mobil
`models/layout.py` nyimpen koordinat relatif tiap vertex graph. Fungsi `arah(dari, ke)` bandingin koordinat dua vertex dan hasilnya `KIRI`, `KANAN`, `MAJU`, atau `MUNDUR`. Dipakai menu 11 buat bikin petunjuk kayak "Dari MASUK, belok KIRI ke A".

Ini bukan struktur data yang dinilai, cuma pembantu visualisasi supaya graph lebih gampang dibayangkan di CLI. Animasinya pakai `time.sleep`, tapi default mati dan ditanya dulu ke operator.

## Invariant yang dijaga

1. `kosong + terisi == total slot == 15`
2. `jumlah slot terisi == len(active) == len(active_plates)`
3. Total slot per zona sama dengan total Array List slot.
4. Plat di `active_plates` ga boleh muncul dua kali di `WaitingQueue`, dan satu plat cuma boleh ada di satu antrean.
   Selama antrean sebuah kategori ada isinya, ga ada slot kosong untuk kategori itu.
5. Kode slot di `active` selalu nunjuk ke slot yang penghuninya plat itu.
6. Plat yang disimpan sudah lolos `validasi_plat()`.

Semua dicek di `laporan_konsistensi()` dan ditampilin di menu 10.

## Kompleksitas singkat

| Operasi | Kompleksitas |
|---|---|
| Cari slot kosong lewat Tree | O(zona × kategori × slot), di sini kecil |
| Cari kendaraan aktif | O(1) rata-rata (Dictionary) |
| Cek duplikat plat | O(1) rata-rata (Set) |
| Enqueue/dequeue antrean | O(1) |
| Append riwayat | O(1) |
| Previous/next riwayat | O(1) |
| Push/pop/peek audit | O(1) |
| BFS/DFS graph | O(V + E) |
| Tampil tree | O(V) |
