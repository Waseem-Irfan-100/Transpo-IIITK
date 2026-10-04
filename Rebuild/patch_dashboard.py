"""
Rewires Dashboard.jsx to use the backend trip search.
Usage (repo root):  python scripts/patch_dashboard.py web/src/components/Dashboard.jsx
Safe: every edit must match exactly once, otherwise NOTHING is written. A .bak copy is kept.
"""
import re, sys, shutil

path = sys.argv[1]
raw = open(path, encoding="utf-8", newline="").read()
crlf = "\r\n" in raw
src = raw.replace("\r\n", "\n")

edits = []   # (name, regex, replacement)

def E(name, pattern, repl, flags=re.S):
    edits.append((name, re.compile(pattern, flags), repl))

E("import helpers", r'import "\./Dashboard\.css";',
  'import "./Dashboard.css";\n'
  'import { fetchStopList, fetchDestinations, searchTrips, fetchTrip, toDepartures, QR_FROM } from "../tripSearch";')

E("route map uses /trips/{id}",
  r'const url = `\$\{API_BASE\}/trips_full/match.*?setRouteMapData\(data\);',
  'const data = dep.tripId ? await fetchTrip(dep.tripId) : [];\n      setRouteMapData(data);')

E("drop 17k-row /trips_full download",
  r'fetch\(`\$\{API_BASE\}/trips_full`\)\s*\.then\(res => res\.json\(\)\)\s*\.then\(data => setTripsFullData\(data\)\)\s*\.catch\(\(\) => \{ \}\);\s*',
  '')

E("destFilter becomes derived", r'const \[destFilter, setDestFilter\] = useState\("Pala"\);\n\s*', '')

E("new search state",
  r'(const \[routeLabel, setRouteLabel\] = useState\("Nechiphuzhoor to Pala"\);)',
  r'\1\n'
  '  // A -> B search (server decides which trips qualify)\n'
  '  const [search, setSearch] = useState({ from: "Nechiphuzhoor", to: "Pala" });\n'
  '  const [tripResults, setTripResults] = useState([]);\n'
  '  const [searching, setSearching] = useState(false);\n'
  '  const destFilter = search.to;')

E("scroll reset", r'\[activeStopId, busView\]', '[search.from, search.to, busView]')

E("activeStop derived from search",
  r'const activeStop = \(STOPS && STOPS\.length > 0\) \? .*?: null;',
  'const _fromL = search.from.toLowerCase();\n'
  '  const activeStop = {\n'
  '    name: search.from,\n'
  '    id: (_fromL.includes("gate") || _fromL.includes("iiit")) ? "iiit_kottayam_gate" : _fromL === "pala" ? "pala" : _fromL.replace(/\\s+/g, "_"),\n'
  '  };')

E("departures from trip search",
  r'const departures = useMemo\(.*?\[activeStop, ksrtcData, now, destFilter, boardingFilter\]\s*\);',
  '''useEffect(() => {
    if (busView !== "list") return;
    let cancelled = false;
    setSearching(true);
    searchTrips(search.from, search.to)
      .then((r) => { if (!cancelled) setTripResults(r); })
      .catch(() => { if (!cancelled) setTripResults([]); })
      .finally(() => { if (!cancelled) setSearching(false); });
    return () => { cancelled = true; };
  }, [search.from, search.to, busView]);

  const departures = useMemo(() => {
    let deps = toDepartures(tripResults, now, search.to);
    if (activeStop.id === "pala" && boardingFilter !== "All") {
      deps = deps.filter((dep) => {
        const note = (dep.note || "").toLowerCase();
        if (boardingFilter === "Kottaramattom") return note.includes("kottaramattam") || dep.type === "private";
        if (boardingFilter === "KSRTC Depot") return note.includes("depot") || (dep.type === "ksrtc" && !note.includes("kottaramattam"));
        if (boardingFilter === "Pala Town (KSRTC Private Stand)") return note.includes("private stand") || dep.type === "private";
        return true;
      });
    }
    return deps;
  }, [tripResults, now, search.to, activeStop.id, boardingFilter]);''')

E("quick route selection", r'const selectQuickRoute = \(stopId, filter, label\) => \{.*?\n  \};',
  'const selectQuickRoute = (from, to, label) => {\n'
  '    setSearch({ from, to });\n    setBoardingFilter("All");\n    setRouteLabel(label);\n    setBusView("list");\n  };')

E("custom search", r'const handleCustomSearch = \(e\) => \{.*?\n  \};',
  'const handleCustomSearch = (e) => {\n'
  '    e.preventDefault();\n'
  '    if (!customOrigin || !customDest) return;\n'
  '    setSearch({ from: customOrigin.trim(), to: customDest.trim() });\n'
  '    setBoardingFilter("All");\n'
  '    setRouteLabel(`${customOrigin} \u2192 ${customDest}`);\n'
  '    setBusView("list");\n  };')

E("origin dropdown from backend",
  r'const originOptions = useMemo\(\(\) => \{\s*return STOPS\.map\(s => s\.name\)\.sort\(\);\s*\}, \[STOPS\]\);',
  'const [stopNames, setStopNames] = useState([]);\n'
  '  useEffect(() => { fetchStopList().then((l) => setStopNames(l.map((s) => s.name))).catch(() => { }); }, []);\n'
  '  const originOptions = stopNames;')

E("destination dropdown from backend",
  r'const availableDestinations = useMemo\(\(\) => \{.*?\}, \[customOrigin, STOPS, tripsFullData\]\);',
  'const [destNames, setDestNames] = useState([]);\n'
  '  useEffect(() => {\n'
  '    if (!customOrigin) { setDestNames(stopNames); return; }\n'
  '    let cancelled = false;\n'
  '    fetchDestinations(customOrigin)\n'
  '      .then((l) => { if (!cancelled) setDestNames(l); })\n'
  '      .catch(() => { if (!cancelled) setDestNames(stopNames); });\n'
  '    return () => { cancelled = true; };\n'
  '  }, [customOrigin, stopNames]);\n'
  '  const availableDestinations = destNames;')

E("quick routes always listed",
  r'\]\.filter\(\(qr\) => \{\s*const s = STOPS\.find\(\(st\) => st\.id === qr\.id\);\s*return s && resolveDepartures\(s, now, qr\.filter, tripsFullData\)\.length > 0;\s*\}\);',
  '].map((qr) => ({ ...qr, from: QR_FROM[qr.id] || qr.id, to: qr.filter }));')

E("quick route click", r'selectQuickRoute\(qr\.id, qr\.filter, qr\.label\)', 'selectQuickRoute(qr.from, qr.to, qr.label)')

out = src
for name, rx, repl in edits:
    n = len(rx.findall(out))
    if n != 1:
        sys.exit(f"ABORTED, nothing written: edit '{name}' matched {n} times (expected 1). "
                 "Your Dashboard.jsx differs from the version I patched.")
    out = rx.sub(lambda m, r=repl, rx=rx: m.expand(r) if "\\1" in r else r, out, count=1)

shutil.copyfile(path, path + ".bak")
open(path, "w", encoding="utf-8", newline="").write(out.replace("\n", "\r\n") if crlf else out)
print(f"patched {len(edits)} places. Backup: {path}.bak")
