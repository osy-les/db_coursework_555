from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Optional

@dataclass
class Home:
    id: str
    name: str

@dataclass
class Room:
    id: str
    name: str

@dataclass
class Device:
    id: str
    name: str
    serial: str
    type: str
    state: dict[str, Any]
