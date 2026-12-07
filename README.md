# Smart Parking Lot Simulator

Program CLI sederhana buat simulasi parkir. Ohya, ini tugas kelompok Praktikum Struktur Data. Alur utamanya: kendaraan datang, dapat slot sesuai kategori, kalau slot penuh ya ngantre, terus pas keluar slotnya dibebasin lagi. Datanya sengaja disimpen segala kedalam struktur data yang dipelajari, jadi bukan cuma "jadiin list terus selesai".

## Siapa kerjain apa

| Nama | Yang dikerjain |
|------|----------------|
| Albiriva | Data slot, zona, kendaraan. Pakai Array List, Dictionary, dan Set |
| Anasya | Antrean kendaraan (Queue), riwayat (Doubly Linked List), proses masuk-keluar |
| Ghifari | Graph jalur parkir, Stack audit/undo, Tree, terus nyatuin laporan + `main.py` |

## Isi folder

```text
mini_project/
├── main.py                       # menu CLI
├── models/
│   ├── data_model.py             # Slot, Zone, Vehicle, Transaction, SlotSnapshot
│   ├── node.py                   # Node untuk linked list, stack, queue, tree
│   └── layout.py                 # Koordinat vertex + hitung arah kiri/kanan
├── structures/
│   ├── queue.py
│   ├── doubly_linked_list.py
│   ├── stack.py
│   ├── graph.py
│   └── tree.py
├── services/
│   ├── parking_service.py        # aturan masuk/keluar, validasi, konsistensi
│   ├── report_service.py         # denah, ringkasan, jalur, riwayat
│   └── animasi_service.py        # frame animasi mobil keluar dari slot
├── utils/
│   └── input_helper.py
├── tests/
│   └── test_simulasi.py
├── docs/
│   ├── rancangan_struktur_data.md
│   ├── diagram.md
│   └── pengujian.md
└── README.md
```

## Cara jalanin

Buka terminal di folder proyek, lalu:

```powershell
cd mini_project
python main.py
```

Kalau `python` belum dikenali, coba `py -3 main.py`. Kalau masih error, berarti Python belum masuk PATH — bisa di reinstall dengan centang **Add Python to PATH**, atau sementara pakai `uv run python main.py`.

Coba jalankan tes juga:

```powershell
python tests/test_simulasi.py
```

Ga ada library tambahan, jadi ga perlu install apa-apa.

## Menu yang ada

```text
1.  Lihat denah, status slot & hierarki zona
2.  Kendaraan masuk
3.  Cari kendaraan aktif berdasarkan plat
4.  Lihat antrean kendaraan
5.  Proses antrean berikutnya
6.  Kendaraan keluar
7.  Riwayat transaksi (navigasi)
8.  Audit / Undo perubahan terakhir
9.  Jalur antar zona (BFS / DFS)
10. Laporan ringkas & cek konsistensi
11. Simulasi arah kendaraan
0.  Keluar
```

## Contoh pemakaian

```text
Pilih menu [0-11]: 2
Plat nomor kendaraan (contoh B1234XYZ): b 123
Kategori: 1) MOTOR   2) MOBIL
Pilih kategori [1/2]: 1
[OK] B123 berhasil menempati A01 (A/MOTOR). Jalur masuk: MASUK -> A.
```

Kalau plat yang sama dimasukin lagi:

```text
[GAGAL] B123 sudah aktif di area parkir (duplikat ditolak).
```

Plat aneh-aneh juga ditolak (minimal 3 karakter, ada huruf dan angkanya):

```text
Plat nomor kendaraan (contoh B1234XYZ): !!!
[GAGAL] Plat hanya boleh berisi huruf A-Z dan angka 0-9 (3-12 karakter).
```

Pas keluar, jalur keluar ikut kebawa:

```text
Pilih menu [0-11]: 6
Plat nomor yang akan keluar: B123
[OK] B123 keluar dari A01. Durasi 75 menit, tarif Rp4.000. Jalur keluar: A -> C -> B -> KELUAR.
```

## Aturan yang dipakai

- Motor cuma mendapat slot `MOTOR`, mobil cuma slot `MOBIL`. Kalau penuh, masuk antrean.
- Antrean FIFO, satu antrean per kategori (motor dan mobil). Yang depan belum dapat slot, yang belakang ga boleh nyalip, dan pendatang baru juga ga boleh melompati antrean. Mobil yang buntu ga nahan motor.
- Tarif motor Rp2.000/jam, mobil Rp5.000/jam. Durasi dibulatkan ke atas, minimal 1 jam.
- Plat bebas spasi dan huruf kecil, tapi harus 3–12 karakter A-Z/0-9, ada huruf dan ada angkanya.
- Undo cuma untuk perubahan `MASUK` terakhir. Kalau sudah keluar dan transaksi tercatat, undo ga boleh. Kendaraan yang masuk dari antrean juga ga bisa di-undo (nanti hilang dari sistem). Slot yang bebas karena undo langsung ditawarkan ke antrean.
- Jumlah slot 15: A01–A05 motor, B01–B05 mobil, C01–C03 motor, C04–C05 mobil.

## Gunanya graph di sini

Biar ga cuma jadi hiasan, graph dipakai langsung di alur:

- Waktu kendaraan **masuk**, dihitung rute terpendek dari `MASUK` ke zona slot yang didapat (pakai BFS).
- Waktu kendaraan **keluar**, dihitung rute dari zona ke `KELUAR`.
- Menu 9 bisa bandingin BFS dan DFS. Hasilnya sengaja beda: BFS cari yang terpendek, DFS nurutin cabang paling dalam.

Contoh:

```text
BFS: MASUK -> B -> KELUAR
DFS: MASUK -> A -> C -> B -> KELUAR
```

## Gunanya tree di sini

Node slot di Tree nyimpen objek Slot asli. Jadi `find_available_slot()` beneran nurunin `SMART PARKING -> zona -> kategori -> slot` buat cari slot kosong. Di menu 1, Tree juga nampilin status tiap slot.

## Simulasi arah di CLI (menu 11)

Menu 11 nampilin peta ASCII + petunjuk belok kiri/kanan. Arahnya dihitung dari peta koordinat di `models/layout.py`, jadi bukan teks yang di-hardcode per rute.

```text
PETA JALUR & ARAH
==========================================================
                      [MASUK]
                     /        \
              KIRI  v          v  KANAN
                  [A]         [B]
                    \       /   |
                     v     v    |
                       [C]      |  KIRI
                                v
                           [KELUAR]
----------------------------------------------------------
Edge: MASUK-A, MASUK-B, A-C, C-B, B-KELUAR (dua arah)
```

Kalau pilih kendaraan aktif, keluar petunjuknya kayak gini:

```text
Rute masuk:
  1. Dari MASUK, belok KIRI ke A
  2. Parkir di A01 (baris depan, sisi kiri)

Rute keluar (prediksi):
  1. Dari A01, keluar Zona A, belok KANAN ke C
  2. Dari C, belok KANAN ke B
  3. Dari B, belok KIRI ke KELUAR
```

Program bakal nanya `Pakai animasi mobil? [y/N]:`. Default-nya `N` (langsung tampil semua). Kalau `y`, mobilnya beneran keluar dari slot dulu, baru jalan di jalur sampai gerbang. Tiap frame muncul bergantian dengan jeda 0,5 detik:

```text
--- Frame 1: masih parkir ---
 SLOT A : [A01 B123🚗] [A02      ] [A03      ]
 JALUR  : [MASUK]----[A]----[C]----[B]----[KELUAR]
         B123 masih parkir di A01

--- Frame 2: keluar dari slot ---
 SLOT A : [A01      ] [A02      ] [A03      ]   <- slot sekarang kosong
 JALUR  : [MASUK]----[🚗A]----[C]----[B]----[KELUAR]
         B123 keluar dari A01, menuju Zona A

--- Frame: di jalur ---
 JALUR  : [MASUK]----[A]----[🚗C]----[B]----[KELUAR]
         B123 sedang melewati C

--- Frame akhir: sampai di gerbang ---
 JALUR  : [MASUK]----[A]----[C]----[B]----[🚗KELUAR]
         B123 sudah keluar dari area parkir.
```

Kalau terminal ga bisa nampilin emoji, simbolnya otomatis ganti ke `>>`. Animasi ini cuma di menu 11, jadi alur keluar di menu 6 tetap cepat seperti biasa.

## Data

Data cuma disimpen selama program jalan. Belum pakai JSON/CSV, sesuai kesepakatan kelompok.

## Upload ke GitHub

Sebelum push, pastikan `.gitignore` sudah ada supaya `__pycache__` dan file hasil tes ga ikut ke-upload. Isi folder `mini_project/` sebaiknya jadi root repo, jadi orang yang clone tinggal `python main.py`.

Dokumen lain:
- `docs/rancangan_struktur_data.md`
- `docs/diagram.md`
- `docs/pengujian.md`
- `docs/review_kode_dan_naskah_presentasi.md` (review per anggota + naskah presentasi)
