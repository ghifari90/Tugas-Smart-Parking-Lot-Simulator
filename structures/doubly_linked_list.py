"""Riwayat transaksi parkir (Doubly Linked List).

Pemilik tugas: Anasya
Operasi: append, previous, next, current, reset_cursor, cek batas kursor.
"""
from __future__ import annotations

from typing import Any, Optional

from models.node import DoublyNode


class ParkingHistory:
    def __init__(self) -> None:
        self.head: Optional[DoublyNode] = None
        self.tail: Optional[DoublyNode] = None
        self.current: Optional[DoublyNode] = None
        self.size = 0

    def append(self, data: Any) -> DoublyNode:
        node = DoublyNode(data)
        if self.tail is None:
            self.head = self.tail = self.current = node
        else:
            self.tail.next = node
            node.prev = self.tail
            self.tail = node
            self.current = node
        self.size += 1
        return node

    def reset_cursor(self) -> None:
        """Kursor mulai dari transaksi terbaru."""
        self.current = self.tail

    def current_data(self) -> Optional[Any]:
        return self.current.data if self.current else None

    def bisa_sebelumnya(self) -> bool:
        return self.current is not None and self.current.prev is not None

    def bisa_berikutnya(self) -> bool:
        return self.current is not None and self.current.next is not None

    def previous(self) -> Optional[Any]:
        if self.current is None:
            return None
        if self.current.prev is not None:
            self.current = self.current.prev
        return self.current.data

    def next(self) -> Optional[Any]:
        if self.current is None:
            return None
        if self.current.next is not None:
            self.current = self.current.next
        return self.current.data

    def to_list(self) -> list[Any]:
        hasil = []
        node = self.head
        while node is not None:
            hasil.append(node.data)
            node = node.next
        return hasil

    def is_empty(self) -> bool:
        return self.size == 0

    def __len__(self) -> int:
        return self.size
