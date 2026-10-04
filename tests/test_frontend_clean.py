"""§7: frontend is a thin client - no static timings, no /trips_full, none of the old heuristics."""
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "web", "src")


def sources():
    for base, _, files in os.walk(SRC):
        for f in files:
            if f.endswith((".js", ".jsx", ".ts", ".tsx")):
                p = os.path.join(base, f)
                yield p, open(p, encoding="utf-8", errors="ignore").read()


@pytest.mark.parametrize("needle", ["trips_full", "resolveDepartures", "getTripEta", "mapOriginToId",
                                    "isNorthBoundFromPala", "TRIPS_FULL"])
def test_old_logic_is_gone(needle):
    hits = [os.path.relpath(p, SRC) for p, s in sources() if needle in s]
    assert hits == []


def test_no_static_bus_timings_in_frontend():
    """A static timetable looks like many 'time: "HH:MM"' / ['HH:MM', ...] literals."""
    bad = {}
    for p, s in sources():
        n = len(re.findall(r"""["'](?:[01]?\d|2[0-3]):[0-5]\d["']""", s))
        if n > 12:
            bad[os.path.relpath(p, SRC)] = n
    assert bad == {}, f"static timings found: {bad}"


def test_search_uses_backend_endpoints():
    s = "".join(src for _, src in sources())
    assert "/trips/search" in s and "/trips/destinations" in s
