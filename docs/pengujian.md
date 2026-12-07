# Bukti Pengujian

## Cara jalankan

```powershell
cd mini_project
python tests/test_simulasi.py
```

Kalau `python` belum dikenali, pakai `uv run python tests/test_simulasi.py`.

Tes pakai `JamTetap` (clock buatan) supaya durasi, tarif, dan urutan antrean bisa dicek dengan angka yang pasti.

## Daftar skenario

| No | Skenario | Hasil |
|----|----------|-------|
| 1 | Plat aktif tidak boleh masuk dua kali | Lulus |
| 2 | Slot terisi tidak boleh dipakai kendaraan lain | Lulus |
| 3 | Keluar tanpa catatan masuk aktif ditolak | Lulus |
| 4 | Antrean diproses sesuai FIFO | Lulus |
| 5 | Jumlah slot kosong/terisi selalu konsisten | Lulus |
| 6 | Undo hanya untuk perubahan `MASUK` terakhir | Lulus |
| 7 | BFS dan DFS menghasilkan jalur berbeda | Lulus |
| 8 | Gerbang dua arah: `KELUAR -> MASUK` ada | Lulus |
| 9 | Tree dipakai nyata untuk cari slot kosong | Lulus |
| 10 | Cari kendaraan aktif berdasarkan kunci plat | Lulus |
| 11 | Plat tidak valid (`!!!`, `123`, `ABC`) ditolak | Lulus |
| 12 | Previous/next di ujung riwayat kasih keterangan | Lulus |
| 13 | Arah dihitung dari koordinat (kiri/kanan) | Lulus |
| 14 | Peta ASCII & petunjuk arah sesuai edge graph | Lulus |
| 15 | Simulasi langkah tanpa animasi bisa dicetak | Lulus |
| 16 | Animasi mobil keluar dari slot lalu lewat jalur | Lulus |
| 17 | Undo ditolak setelah keluar memicu antrean otomatis | Lulus |
| 18 | Tidak ada import `collections`/`queue`/`heapq`/`networkx` | Lulus |
| 19 | FIFO per kategori: motor tidak diserobot saat mobil di depan buntu | Lulus |
| 20 | Undo membebaskan slot dan langsung dilayani antrean | Lulus |
| 21 | Undo ditolak untuk kendaraan yang masuk dari antrean | Lulus |
| 22 | Jam sistem mundur saat keluar tidak membuat program crash | Lulus |

## Potongan hasil uji

```text
[1] Plat aktif tidak boleh masuk dua kali
  masuk ' b 123 ' -> B123 berhasil menempati A01 (A/MOTOR). Jalur masuk: MASUK -> A.
  masuk 'B123'    -> B123 sudah aktif di area parkir (duplikat ditolak).

[4] Antrean diproses sesuai FIFO
  antrean awal: ['M009', 'M010']
  setelah M001 keluar: M001 keluar dari A01. Durasi 70 menit, tarif Rp4.000. Jalur keluar: A -> C -> B -> KELUAR.
  lanjutan: M009 berhasil menempati A01 (A/MOTOR). Jalur masuk: MASUK -> A.
  antrean sekarang: ['M010']

[5] Jumlah slot kosong/terisi selalu konsisten
  {'total_slot': 15, 'terisi': 8, 'kosong': 7, 'aktif_dict': 8, 'aktif_set': 8, 'antrean': 0, 'riwayat': 2, 'audit': 12, 'pendapatan': 8000, 'konsisten': True}

[7] BFS vs DFS sengaja menghasilkan jalur berbeda
  BFS (pendek): MASUK -> B -> KELUAR
  DFS (dalam)  : MASUK -> A -> C -> B -> KELUAR

[8] Gerbang dua arah: KELUAR -> MASUK tetap ada
  KELUAR -> MASUK: KELUAR -> B -> MASUK

[9] Tree dipakai nyata untuk cari slot kosong
  cari motor -> A01
  cari mobil -> B01
  setelah T001 masuk -> A02

[10] Menu cari kendaraan aktif berdasarkan kunci plat
  [OK] C123 ditemukan aktif di B01.
  Plat       : C123
  Kategori   : MOBIL
  Slot       : B01 (Zona B)
  Rute keluar: B -> KELUAR
  C123 tidak ditemukan di daftar kendaraan aktif.

[11] Plat tidak valid ditolak (termasuk '!!!')
  Plat hanya boleh berisi huruf A-Z dan angka 0-9 (3-12 karakter).
  Plat harus memuat minimal satu huruf.
  Plat harus memuat minimal satu angka.

==========================================================
[13] Arah dihitung dari koordinat, bukan di-hardcode
  MASUK->A : KIRI
  MASUK->B : KANAN
  A->C     : KANAN
  B->KELUAR: KIRI
  A01      : baris depan, sisi kiri
  B04      : baris belakang, sisi kanan

[14] Peta ASCII & petunjuk arah sesuai edge graph
PETA JALUR & ARAH
==========================================================
                      [MASUK]
                     /        \
              KIRI  v          v  KANAN
                  [A] ------> [B]
                    \       /   |
                     v     v    |
                       [C]      |  KIRI
                                v
                           [KELUAR]
----------------------------------------------------------
Edge: MASUK-A, MASUK-B, A-C, C-B, B-KELUAR (dua arah)
PETUNJUK ARAH
----------------------------------------------------------
  1. Dari MASUK, belok KIRI ke A
  2. Parkir di A01 (baris depan, sisi kiri)
PETUNJUK ARAH
----------------------------------------------------------
  1. Dari A01, keluar Zona A, belok KANAN ke C
  2. Dari C, belok KANAN ke B
  3. Dari B, belok KIRI ke KELUAR

[15] Simulasi langkah bisa dicetak tanpa animasi
[Langkah 1/3]
[Langkah 2/3]
[Langkah 3/3]
  -- SELESAI --

[16] Animasi: mobil keluar dari slot lalu lewat jalur
--- Frame 1: masih parkir ---
 SLOT A : [A01 V123>>] [A02      ] [A03      ] [A04      ] [A05      ]
 JALUR  : [MASUK]----[A]----[C]----[B]----[KELUAR]
         V123 masih parkir di A01

--- Frame 2: keluar dari slot ---
 SLOT A : [A01      ] [A02      ] [A03      ] [A04      ] [A05      ]   <- slot sekarang kosong
 JALUR  : [MASUK]----[>>A]----[C]----[B]----[KELUAR]
         V123 keluar dari A01, menuju Zona A

--- Frame akhir: sampai di gerbang ---
 JALUR  : [MASUK]----[A]----[C]----[B]----[>>KELUAR]
         V123 sudah keluar dari area parkir.

==========================================================
[17] Undo ditolak setelah keluar memicu antrean otomatis
  lanjutan : N009 berhasil menempati A01 (A/MOTOR). Jalur masuk: MASUK -> A.
  audit top: KELUAR
  undo     : Perubahan terakhir adalah KELUAR dan sudah memicu transaksi; undo tidak diizinkan.

[18] Struktur data tidak memakai collections/queue/heapq bawaan
  tidak ada import terlarang di mini_project

[19] FIFO per kategori: motor tidak diserobot saat mobil di depan buntu
  M009 menempati : A01
  M010           : Slot MOTOR penuh. M010 masuk antrean MOTOR (posisi 1). Jalur dihitung setelah kendaraan mendapat slot.

[20] Undo membebaskan slot dan langsung dilayani antrean
  undo M008 : Undo berhasil: M008 dibatalkan, C03 kembali kosong.
  lanjutan  : M009 berhasil menempati C03 (C/MOTOR). Jalur masuk: MASUK -> A -> C.

[21] Undo ditolak untuk kendaraan yang masuk dari antrean
  undo M009 : Perubahan terakhir berasal dari antrean; undo ditolak agar kendaraan tidak hilang.

[22] Jam sistem mundur saat keluar tidak membuat program crash
  keluar: B123 keluar dari A01. Durasi 0 menit, tarif Rp2.000. Jalur keluar: A -> C -> B -> KELUAR.

==========================================================
SEMUA 23 SKENARIO LULUS
==========================================================
```

Angka 23 itu 22 skenario assertion + 1 bagian contoh tampilan. `V123>>` muncul karena konsol pengujian memakai encoding cp1252, jadi emoji otomatis diganti `>>`. Di terminal UTF-8 akan tampil 🚗.

## Contoh jalur per zona (dari graph)

```text
JALUR PARKIR PER ZONA (dihitung dari graph memakai BFS)
==========================================================
  Zona A
    Masuk  : MASUK -> A
    Keluar : A -> C -> B -> KELUAR
  Zona B
    Masuk  : MASUK -> B
    Keluar : B -> KELUAR
  Zona C
    Masuk  : MASUK -> A -> C
    Keluar : C -> B -> KELUAR
```

## Contoh tree ikut nampilin status

```text
HIERARKI ZONA (TREE - dipakai untuk cari slot kosong)
==========================================================
SMART PARKING
+-- A
  +-- MOTOR
    +-- A01 [TERISI B123]
    +-- A02 [TERISI F789]
    +-- A03 [KOSONG]
+-- B
  +-- MOBIL
    +-- B01 [TERISI D456]
    +-- B02 [KOSONG]
+-- C
  +-- MOTOR
    +-- C01 [KOSONG]
```

## Contoh sesi CLI

```text
==========================================================
     SMART PARKING LOT SIMULATOR - CLI
==========================================================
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

Pilih menu [0-11]: 2
Plat nomor kendaraan (contoh B1234XYZ): B123
Kategori: 1) MOTOR   2) MOBIL
Pilih kategori [1/2]: 1
[OK] B123 berhasil menempati A01 (A/MOTOR). Jalur masuk: MASUK -> A.

Pilih menu [0-11]: 3
Plat yang ingin dicari: b 123
[OK] B123 ditemukan aktif di A01.
----------------------------------------------------------
  Plat       : B123
  Kategori   : MOTOR
  Slot       : A01 (Zona A)
  Rute keluar: A -> C -> B -> KELUAR
```

## Kondisi tepi lain yang dijaga

- Input plat kosong → diminta ulang.
- Pilihan menu di luar 0–11 → diminta ulang, ga crash.
- Antrean kosong saat menu 5 → ada pesan "Antrean kosong".
- Riwayat kosong saat menu 7 → ada pesan "Riwayat masih kosong".
- Previous di transaksi terlama → "Sudah berada di transaksi terlama." (ga diam saja).
- Next di transaksi terbaru → "Sudah berada di transaksi terbaru."
- Stack audit kosong saat menu 8 → "Belum ada perubahan".
- Vertex graph salah saat menu 9 → `ValueError` ditangkap dan ditampilkan.
- Ctrl+C / EOF → program keluar dengan pesan ramah.
