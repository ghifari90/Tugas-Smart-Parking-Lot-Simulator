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
```
