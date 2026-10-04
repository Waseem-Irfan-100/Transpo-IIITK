"""Name normalisation. One implementation for stops and operators; the frontend never normalises names."""
from __future__ import annotations

import json
import re
from typing import Dict, Iterable, Optional


def name_key(name: Optional[str]) -> str:
    """Case/space/punctuation-insensitive key: "St. Rocky's" -> "st rocky s"."""
    return re.sub(r"[^a-z0-9]+", " ", str(name or "").lower()).strip()


class StopNormalizer:
    """Resolves any spelling of a stop to its canonical name (import time) or id (query time)."""

    def __init__(self, key_to_value: Dict[str, object]):
        self._map = key_to_value

    # factories -------------------------------------------------------------
    @classmethod
    def from_seed(cls, aliases_path: str, known_names: Iterable[str]) -> "StopNormalizer":
        seed = json.load(open(aliases_path, encoding="utf-8"))["stops"]
        m: Dict[str, str] = {name_key(n): n for n in known_names}
        for alias, canon in seed.items():
            m[name_key(alias)] = canon
            m.setdefault(name_key(canon), canon)
        return cls(m)

    @classmethod
    def from_alias_table(cls, alias_to_stop_id: Dict[str, int]) -> "StopNormalizer":
        return cls(dict(alias_to_stop_id))

    # api -------------------------------------------------------------------
    def resolve(self, name: Optional[str]):
        return self._map.get(name_key(name))

    def canonical(self, name: Optional[str]) -> str:
        """Canonical name, or the cleaned input when the spelling is unknown (callers must then check)."""
        v = self.resolve(name)
        return v if isinstance(v, str) else re.sub(r"\s+", " ", str(name or "").strip())

    def keys(self):
        return self._map.keys()


class OperatorNormalizer:
    """'St Rocky' / "St Rocky's", 'ST George' / 'St George' ... -> one operator. Unknown names are kept as-is."""

    def __init__(self, aliases_path: str):
        seed = json.load(open(aliases_path, encoding="utf-8"))["operators"]
        self._map = {name_key(a): c for a, c in seed.items()}

    def canonical(self, name: Optional[str]) -> str:
        raw = re.sub(r"\s+", " ", str(name or "").strip())
        return self._map.get(name_key(raw), raw)
