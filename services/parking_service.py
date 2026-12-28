"""Orkestrasi simulasi parkir.

Pemilik tugas:
- Anasya : Queue, Doubly Linked List, proses masuk/keluar.
- Ghifari: Graph (dipakai di alur masuk/keluar), Stack audit/undo,
           Tree untuk pencarian slot, integrasi laporan.
- Albiriva: model Slot/Zona/Kendaraan + List/Dict/Set yang dipakai di sini.
"""
from __future__ import annotations

from datetime import datetime
from typing import Callable, Optional

from models.data_model import (
    KATEGORI_MOTOR,
    KATEGORI_MOBIL,
    KATEGORI_VALID,
    Slot,
    SlotSnapshot,
    Transaction,
    Vehicle,
    Zone,
    format_rupiah,
    validasi_plat,
)
from structures.doubly_linked_list import ParkingHistory
from structures.graph import ParkingGraph
from structures.queue import WaitingQueue
from structures.stack import AuditStack
from structures.tree import CategoryTree

# Penanda snapshot untuk kendaraan yang masuk dari antrean (tidak boleh di-undo).
KET_DARI_ANTREAN = "Dari antrean"


class ParkingService:
    """Seluruh state program disimpan di sini selama aplikasi berjalan."""

    def __init__(self, clock: Optional[Callable[[], datetime]] = None) -> None:
        # clock bisa diganti saat pengujian agar durasi/tarif deterministik.
        self._clock = clock or datetime.now

        # Array List slot (dipakai juga oleh tiap Zone untuk denah & hitungan).
        self.zones: list[Zone] = []
        self.slots: list[Slot] = []

        # Dictionary akses cepat: plat -> Vehicle aktif.
        self.active: dict[str, Vehicle] = {}
        # Set plat aktif untuk mencegah kendaraan terdaftar dua kali.
        self.active_plates: set[str] = set()
        self._slot_by_code: dict[str, Slot] = {}

        # Struktur data buatan sendiri.
        # Satu antrean per kategori: kendaraan buntu tidak menahan kategori lain.
        self.waiting = {kategori: WaitingQueue() for kategori in KATEGORI_VALID}
        self.history = ParkingHistory()
        self.audit = AuditStack()
        self.graph = ParkingGraph()
        self.tree = CategoryTree()

        self._bangun_tata_letak()

    # ------------------------------------------------------------------ setup
    def _bangun_tata_letak(self) -> None:
        konfigurasi = [
            ("A", "Zona A - Motor", [(KATEGORI_MOTOR, 5)]),
            ("B", "Zona B - Mobil", [(KATEGORI_MOBIL, 5)]),
            ("C", "Zona C - Campur", [(KATEGORI_MOTOR, 3), (KATEGORI_MOBIL, 2)]),
        ]

        for kode, nama, kelompok in konfigurasi:
            zone = Zone(kode, nama)
            nomor = 1
            for kategori, jumlah in kelompok:
                for _ in range(jumlah):
                    kode_slot = f"{kode}{nomor:02d}"
                    slot = Slot(kode_slot, kode, kategori)
                    zone.tambah_slot(slot)
                    self.slots.append(slot)
                    self._slot_by_code[kode_slot] = slot
                    # Tree menyimpan objek Slot asli di node terakhir.
                    self.tree.insert_path([kode, kategori, kode_slot], data=slot)
                    nomor += 1
            self.zones.append(zone)

        # Jalur: ada rute pendek lewat B dan rute panjang lewat A-C-B.
        # Gerbang dua arah, jadi KELUAR -> MASUK juga pasti ada.
        for vertex in ("MASUK", "A", "B", "C", "KELUAR"):
            self.graph.add_zone(vertex)
        for a, b in (
            ("A", "C"),
            ("MASUK", "A"),
            ("MASUK", "B"),
            ("C", "B"),
            ("B", "KELUAR"),
        ):
            self.graph.add_path(a, b)

    def sekarang(self) -> datetime:
        return self._clock()

    # ------------------------------------------------------------- hasil aksi
    @staticmethod
    def _sukses(pesan: str) -> dict:
        return {"ok": True, "pesan": pesan}

    @staticmethod
    def _gagal(pesan: str) -> dict:
        return {"ok": False, "pesan": pesan}

    # ----------------------------------------------------- graph dipakai di sini
    def _rute(self, dari: str, ke: str) -> str:
        try:
            jalur = self.graph.bfs(dari, ke)
        except ValueError:
            return "-"
        return " -> ".join(jalur) if jalur else "tidak tersedia"

    def jalur_per_zona(self) -> list[tuple[str, str, str]]:
        """Dipakai laporan supaya kegunaan graph kelihatan jelas."""
        hasil = []
        for zone in self.zones:
            hasil.append(
                (zone.code, self._rute("MASUK", zone.code), self._rute(zone.code, "KELUAR"))
            )
        return hasil

    # ------------------------------------------------------- slot & pencarian
    def find_available_slot(self, kategori: str) -> Optional[Slot]:
        """Pencarian nyata lewat Tree: root -> zona -> kategori -> slot."""
        return self.tree.cari_slot_kosong(kategori)

    def slot_pertama(self, kategori: str) -> Optional[Slot]:
        """Alias deskriptif untuk pemakaian di pengujian."""
        return self.find_available_slot(kategori)

    def cari_kendaraan_aktif(self, plat: str) -> dict:
        """Cari kendaraan aktif berdasarkan kunci plat (Dictionary O(1))."""
        valid, pesan_valid = validasi_plat(plat)
        if not valid:
            return self._gagal(pesan_valid)
        plat = pesan_valid

        kendaraan = self.active.get(plat)
        if kendaraan is None:
            return self._gagal(f"{plat} tidak ditemukan di daftar kendaraan aktif.")
        if plat not in self.active_plates:
            return self._gagal("Data plat tidak sinkron antara Dictionary dan Set.")

        slot = self._slot_by_code[kendaraan.slot_code]
        return {
            "ok": True,
            "pesan": f"{plat} ditemukan aktif di {slot.code}.",
            "data": {
                "plat": plat,
                "kategori": kendaraan.kategori,
                "slot": slot.code,
                "zone": slot.zone,
                "jam_masuk": kendaraan.jam_masuk.strftime("%H:%M:%S"),
                "rute_keluar": self._rute(slot.zone, "KELUAR"),
            },
        }

    # ------------------------------------------------------------ masuk/keluar
    def _assign(self, plat: str, kategori: str, slot: Slot, keterangan: str) -> dict:
        waktu = self.sekarang()
        slot.tempati(plat)
        kendaraan = Vehicle(plat, kategori, slot.code, waktu)
        self.active[plat] = kendaraan                 # Dictionary
        self.active_plates.add(plat)                  # Set
        self.audit.push(                              # Stack audit
            SlotSnapshot("MASUK", slot.code, None, plat, waktu, keterangan)
        )
        rute = self._rute("MASUK", slot.zone)
        return self._sukses(
            f"{plat} berhasil menempati {slot.code} ({slot.zone}/{kategori}). "
            f"Jalur masuk: {rute}."
        )

    def register_entry(self, plat: str, kategori: str) -> dict:
        valid, pesan_valid = validasi_plat(plat)
        if not valid:
            return self._gagal(pesan_valid)
        plat = pesan_valid
        kategori = kategori.strip().upper()

        if kategori not in KATEGORI_VALID:
            return self._gagal("Kategori harus MOTOR atau MOBIL.")
        if plat in self.active_plates:
            return self._gagal(f"{plat} sudah aktif di area parkir (duplikat ditolak).")
        if any(antrean.contains_plate(plat) for antrean in self.waiting.values()):
            return self._gagal(f"{plat} sudah terdaftar di antrean.")

        slot = self.find_available_slot(kategori)
        if slot is None:
            antrean = self.waiting[kategori]
            antrean.enqueue((plat, kategori))         # Queue FIFO per kategori
            return self._sukses(
                f"Slot {kategori} penuh. {plat} masuk antrean {kategori} (posisi {len(antrean)}). "
                "Jalur dihitung setelah kendaraan mendapat slot."
            )

        return self._assign(plat, kategori, slot, "Pendaftaran langsung")

    def process_waiting_queue(self) -> list[str]:
        """Proses tiap antrean kategori secara FIFO; kalau depannya belum dapat slot, antrean itu berhenti."""
        hasil: list[str] = []
        for kategori, antrean in self.waiting.items():
            while not antrean.is_empty():
                plat, _ = antrean.front()
                slot = self.find_available_slot(kategori)
                if slot is None:
                    hasil.append(
                        f"Antrean terdepan {plat} ({kategori}) masih menunggu slot kosong."
                    )
                    break
                antrean.dequeue()
                pesan = self._assign(plat, kategori, slot, KET_DARI_ANTREAN)["pesan"]
                hasil.append(pesan)

        if not hasil:
            hasil.append("Antrean kosong, tidak ada kendaraan yang diproses.")
        return hasil

    def register_exit(self, plat: str) -> dict:
        valid, pesan_valid = validasi_plat(plat)
        if not valid:
            return self._gagal(pesan_valid)
        plat = pesan_valid

        if plat not in self.active:
            return self._gagal(
                f"Tidak ada catatan masuk aktif untuk {plat}. Periksa kembali plat."
            )

        kendaraan = self.active[plat]
        slot = self._slot_by_code[kendaraan.slot_code]
        # Jam sistem bisa mundur; jangan sampai tarif gagal dihitung dan program crash.
        waktu = max(self.sekarang(), kendaraan.jam_masuk)

        transaksi = Transaction(
            plat=plat,
            kategori=kendaraan.kategori,
            slot_code=slot.code,
            zone=slot.zone,
            jam_masuk=kendaraan.jam_masuk,
        )
        tarif = transaksi.tutup(waktu)

        self.history.append(transaksi)                # Doubly Linked List
        slot.bebaskan()
        del self.active[plat]                         # Dictionary
        self.active_plates.discard(plat)              # Set

        # Antrean diproses dulu. Kalau ada kendaraan antrean yang dapat slot,
        # _assign() akan mendorong snapshot MASUK ke stack. Snapshot KELUAR
        # sengaja di-push PALING TERAKHIR supaya undo tetap diblokir setelah
        # transaksi tercatat, walaupun antrean ikut terproses.
        lanjutan = self.process_waiting_queue()
        self.audit.push(
            SlotSnapshot("KELUAR", slot.code, plat, None, waktu, "Transaksi tercatat")
        )

        rute = self._rute(slot.zone, "KELUAR")
        return {
            "ok": True,
            "pesan": (
                f"{plat} keluar dari {slot.code}. Durasi {transaksi.durasi_menit} menit, "
                f"tarif {format_rupiah(tarif)}. Jalur keluar: {rute}."
            ),
            "lanjutan": lanjutan,
        }

    # -------------------------------------------------------------- audit/undo
    def undo_last_change(self) -> dict:
        """Undo HANYA untuk perubahan MASUK terakhir yang belum memicu transaksi lanjut."""
        if self.audit.is_empty():
            return self._gagal("Belum ada perubahan status slot untuk di-undo.")

        snapshot = self.audit.peek()
        if snapshot.aksi != "MASUK":
            return self._gagal(
                "Perubahan terakhir adalah KELUAR dan sudah memicu transaksi; undo tidak diizinkan."
            )
        if snapshot.keterangan == KET_DARI_ANTREAN:
            return self._gagal(
                "Perubahan terakhir berasal dari antrean; undo ditolak agar kendaraan tidak hilang."
            )

        slot = self._slot_by_code.get(snapshot.slot_code)
        plat = snapshot.plat_sesudah
        if slot is None or plat is None or slot.penghuni != plat:
            # Jangan pop dulu: kalau validasi gagal, catatan audit harus tetap ada.
            return self._gagal("Kondisi slot sudah berubah, undo dibatalkan.")

        self.audit.pop()
        slot.bebaskan()
        self.active.pop(plat, None)
        self.active_plates.discard(plat)
        hasil = self._sukses(f"Undo berhasil: {plat} dibatalkan, {slot.code} kembali kosong.")
        # Slot yang bebas langsung ditawarkan ke antrean, supaya tidak kosong sambil ada yang menunggu.
        if any(not antrean.is_empty() for antrean in self.waiting.values()):
            hasil["lanjutan"] = self.process_waiting_queue()
        return hasil

    # ------------------------------------------------------------ riwayat nav
    def reset_history_cursor(self) -> None:
        self.history.reset_cursor()

    def history_current(self):
        return self.history.current_data()

    def history_previous(self):
        return self.history.previous()

    def history_next(self):
        return self.history.next()

    def bisa_sebelumnya(self) -> bool:
        return self.history.bisa_sebelumnya()

    def bisa_berikutnya(self) -> bool:
        return self.history.bisa_berikutnya()

    # --------------------------------------------------------------- graph/route
    def cari_rute(self, start: str, goal: str, metode: str = "BFS") -> Optional[list[str]]:
        start = start.strip().upper()
        goal = goal.strip().upper()
        if metode.strip().upper() == "DFS":
            return self.graph.dfs(start, goal)
        return self.graph.bfs(start, goal)

    # --------------------------------------------------------------- laporan
    def laporan_konsistensi(self) -> dict:
        terisi = sum(1 for slot in self.slots if not slot.kosong)
        kosong = len(self.slots) - terisi
        total_per_zona = sum(len(zone.slots) for zone in self.zones)
        pendapatan = sum(trx.tarif for trx in self.history.to_list())

        return {
            "total_slot": len(self.slots),
            "terisi": terisi,
            "kosong": kosong,
            "aktif_dict": len(self.active),
            "aktif_set": len(self.active_plates),
            "antrean": sum(len(antrean) for antrean in self.waiting.values()),
            "riwayat": len(self.history),
            "audit": len(self.audit),
            "pendapatan": pendapatan,
            "konsisten": (
                terisi == len(self.active) == len(self.active_plates)
                and kosong + terisi == len(self.slots)
                and total_per_zona == len(self.slots)
            ),
        }
