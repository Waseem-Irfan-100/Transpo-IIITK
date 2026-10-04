"""§7 acceptance: observed times vs the owner's source lists - 0 missing, 0 extra, 0 doubled."""
import collections

import pytest
from sqlalchemy import text

from source_timings import S


def _add(t, m):
    h, mi = map(int, t.split(":"))
    return "%02d:%02d" % divmod(h * 60 + mi + m, 60)


def times_at(db, stop, toward_pala):
    """Times at `stop` of every imported (non-manual) trip, split by whether Pala comes LATER (toward) or not."""
    rows = db.execute(text("""
        SELECT a.trip_id, a.time,
               EXISTS (SELECT 1 FROM stop_times b JOIN stops p ON p.id=b.stop_id
                       WHERE b.trip_id=a.trip_id AND p.name='Pala' AND b.seq > a.seq) AS pala_after
        FROM stop_times a JOIN stops s ON s.id=a.stop_id JOIN trips t ON t.id=a.trip_id
        WHERE s.name=:n AND t.id NOT LIKE 'trip_m%'"""), {"n": stop}).all()
    return sorted(r[1] for r in rows if bool(r[2]) == toward_pala)


# Owner's explicit time decisions (Rebuild/Transpo_Master_Routes.xlsx > Doubled_Trips) that supersede the raw lists:
#  G02  Valavoor 05:30 (Valavoor-Uzhavoor list) -> 05:25 : "5:25am at valavoor" (the Ernakulam list was right)
#  G24  IIIT-Pala KSRTC at Valavoor 17:05 -> 17:08      : "17:03 at iiit gate, valavoor at 17:08 (this is final)"
OWNER_OVERRIDES = {"valavoor_away": {"05:30": "05:25"}, "valavoor_to_pala": {"17:05": "17:08"}}


def _source(key):
    ov = OWNER_OVERRIDES.get(key, {})
    return [ov.get(t, t) for t in S[key]]


CASES = [
    ("Nechiphuzhoor", True, lambda: _source("nechi_to_pala"), 88),
    ("Valavoor", True, lambda: _source("valavoor_to_pala"), 44),
    ("Valavoor", False, lambda: _source("valavoor_away"), 48),
    ("Nechiphuzhoor", False,
     lambda: _source("nechi_to_ekm") + _source("nechi_to_tcr") + [_add(t, 15) for t in S["kottaramattom_list_pala_stand"]], 83),
]


@pytest.mark.parametrize("stop,toward,src,expected", CASES, ids=["nechi->pala", "valavoor->pala", "valavoor away", "nechi away"])
def test_source_list_matches(db, stop, toward, src, expected):
    source = collections.Counter(src())
    assert sum(source.values()) == expected, "source list size drifted"
    got = collections.Counter(times_at(db, stop, toward))
    missing = {t: n - got[t] for t, n in source.items() if got[t] < n}
    extra = {t: got[t] - source[t] for t in got if got[t] > source[t]}
    assert not missing, f"missing: {missing}"
    assert not extra, f"extra/doubled: {extra}"
