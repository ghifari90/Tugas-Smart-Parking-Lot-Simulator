# Diagram Sederhana

## 1. Alur program

```mermaid
flowchart TD
    A[Mulai: 15 slot, graph, tree] --> B[Menu CLI]
    B --> C{Pilihan operator}
    C -->|1 Denah| D[Array List slot + Tree + jalur zona]
    C -->|2 Masuk| E{Plat valid & belum aktif?}
    E -->|Tidak| F[Tolak: format salah / duplikat]
    E -->|Ya| G{Ada slot kosong?}
    G -->|Ya| H[Tree cari slot, tempati, isi Dict+Set, push Stack]
    H --> H2[BFS MASUK -> zona, tampilkan jalur masuk]
    G -->|Tidak| I[Enqueue ke WaitingQueue kategori itu]
    C -->|3 Cari plat| J[Ambil dari Dictionary, tampilkan slot + rute keluar]
    C -->|4/5 Antrean| K[Dequeue FIFO per kategori saat slot tersedia]
    C -->|6 Keluar| L{Ada catatan aktif?}
    L -->|Tidak| M[Tolak]
    L -->|Ya| N[ Tarif, append DLL, bebaskan slot, hapus Dict+Set]
    N --> N2[BFS zona -> KELUAR, tampilkan jalur keluar]
    N2 --> O[Proses antrean otomatis]
    C -->|7 Riwayat| P[Navigasi previous/next + info batas]
    C -->|8 Undo| Q{Top stack = MASUK?}
    Q -->|Ya| Q2{Dari antrean?}
    Q2 -->|Ya| S
    Q2 -->|Tidak| R[Pop, bebaskan slot, hapus Dict+Set, proses antrean]
    Q -->|Tidak| S[Tolak undo]
    C -->|9 Jalur| T[BFS vs DFS]
    C -->|10 Laporan| U[Cek konsistensi]
    C -->|0| V[Selesai]
    D --> B
    F --> B
    H2 --> B
    I --> B
    J --> B
    K --> B
    M --> B
    O --> B
    P --> B
    R --> B
    S --> B
    T --> B
    U --> B
```

## 2. Jalur internal parkir (graph)

Edge dua arah. Ada jalur pendek lewat B dan jalur dalam lewat A–C–B.

```mermaid
graph LR
    M[MASUK] --- A[Zona A]
    M --- B[Zona B]
    A --- C[Zona C]
    C --- B
    B --- K[KELUAR]
```

Contoh hasil:

| Metode | Rute MASUK -> KELUAR | Keterangan |
|--------|----------------------|------------|
| BFS | `MASUK -> B -> KELUAR` | paling pendek |
| DFS | `MASUK -> A -> C -> B -> KELUAR` | menyusuri cabang lebih dalam |

Karena edge dua arah, rute balik juga ada:

```text
KELUAR -> B -> MASUK
```

## 3. Fungsi graph di alur parkir

```text
Kendaraan masuk  -> slot A01 (Zona A) -> Jalur masuk: MASUK -> A
Kendaraan keluar -> dari Zona A       -> Jalur keluar: A -> C -> B -> KELUAR
```

Jadi graph dipakai dua kali dalam satu siklus kendaraan, bukan cuma di menu terpisah.

## 4. Hierarki zona (tree)

Tree nyimpen objek Slot asli di ujung cabang, jadi bisa dipakai cari slot kosong dan nampilin status.

```mermaid
graph TD
    R[SMART PARKING] --> A[Zona A]
    R --> B[Zona B]
    R --> C[Zona C]
    A --> AM[MOTOR]
    B --> BM[MOBIL]
    C --> CM[MOTOR]
    C --> CB[MOBIL]
    AM --> A01[A01]
    AM --> A02[A02]
    BM --> B01[B01]
    CM --> C01[C01]
    CB --> C04[C04]
```

Contoh tampilan di CLI:

```text
SMART PARKING
+-- A
  +-- MOTOR
    +-- A01 [TERISI B123]
    +-- A02 [KOSONG]
```

## 5. Interaksi antar struktur

```mermaid
graph TD
    UI[CLI main.py] --> PS[ParkingService]
    PS --> AL[Array List slots]
    PS --> DICT[Dict plat -> Vehicle]
    PS --> SET[Set plat aktif]
    PS --> Q[Queue antrean]
    PS --> DLL[DLL riwayat]
    PS --> STACK[Stack audit]
    PS --> GRAPH[Graph jalur]
    PS --> TREE[Tree pencarian slot]
    PS --> RS[ReportService]
    RS --> LAYOUT[models/layout.py: arah kiri/kanan]
    LAYOUT --> VIS[Menu 11: peta + simulasi arah]
```

## 6. Visualisasi arah (menu 11)

Menu 11 tidak mengubah alur masuk/keluar. Dia cuma membaca rute yang sudah ada lalu menerjemahkannya jadi petunjuk belok.

```mermaid
flowchart TD
    A[Menu 11] --> B{Pilih sumber}
    B -->|1| C[Ambil kendaraan aktif dari Dictionary]
    B -->|2| D[Input vertex asal & tujuan]
    C --> E[BFS: MASUK -> zona, zona -> KELUAR]
    D --> E
    E --> F[models/layout.py: arah() bandingkan koordinat]
    F --> G[Peta ASCII + petunjuk kiri/kanan]
    G --> H{Pakai animasi?}
    H -->|y| I[AnimasiParkir: frame slot -> jalur -> gerbang]
    H -->|N| J[Cetak semua langkah sekaligus]
    I --> K[models/animasi_service.py: 🚗 + sleep 0.5 + cls]
```

Peta ASCII mengikuti edge yang sebenarnya:

```text
[MASUK] --kiri--> [A] --kanan--> [C] --kanan--> [B] --kiri--> [KELUAR]
   |                                               ^
   +-------------------- kanan --------------------+
```

Jadi tidak ada edge `C–KELUAR`; kendaraan dari Zona C menuju keluar harus lewat Zona B dulu.

### Animasi keluar dari slot

`services/animasi_service.py` bikin frame yang menampilkan mobil keluar dari slotnya dulu, baru lewat jalur. Urutannya diambil dari rute BFS yang sama seperti pesan keluar di menu 6.

```mermaid
flowchart LR
    F1[Frame 1: B123🚗 masih di A01] --> F2[Frame 2: A01 kosong, 🚗 di A]
    F2 --> F3[🚗 di C] --> F4[🚗 di B] --> F5[🚗 di KELUAR]
```

```text
--- Frame 1: masih parkir ---
 SLOT A : [A01 B123🚗] [A02      ] [A03      ]
 JALUR  : [MASUK]----[A]----[C]----[B]----[KELUAR]

--- Frame 2: keluar dari slot ---
 SLOT A : [A01      ] [A02      ] [A03      ]   <- slot sekarang kosong
 JALUR  : [MASUK]----[🚗A]----[C]----[B]----[KELUAR]

--- Frame akhir ---
 JALUR  : [MASUK]----[A]----[C]----[B]----[🚗KELUAR]
         B123 sudah keluar dari area parkir.
```

Kalau encoding terminal tidak mendukung emoji, `AnimasiParkir` otomatis memakai `>>` sebagai pengganti.
