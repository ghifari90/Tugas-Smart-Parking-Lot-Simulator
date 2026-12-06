"""Antrian kendaraan menunggu slot (FIFO).

Pemilik tugas: Anasya
Implementasi: singly linked node, bukan collections.deque.
"""
from __future__ import annotations

from typing import Any, Optional

from models.node import QueueNode


class WaitingQueue:
    def __init__(self) -> None:
        self._head: Optional[QueueNode] = None
        self._tail: Optional[QueueNode] = None
        self._size = 0

    def enqueue(self, item: Any) -> None:
        node = QueueNode(item)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self) -> Optional[Any]:
        if self._head is None:
            return None
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        node.next = None
        return node.data

    def front(self) -> Optional[Any]:
        return self._head.data if self._head else None

    def rear(self) -> Optional[Any]:
        return self._tail.data if self._tail else None

    def is_empty(self) -> bool:
        return self._size == 0

    def contains_plate(self, plat: str) -> bool:
        return any(data[0] == plat for data in self.to_list())

    def to_list(self) -> list[Any]:
        hasil = []
        node = self._head
        while node is not None:
            hasil.append(node.data)
            node = node.next
        return hasil

    def __len__(self) -> int:
        return self._size
