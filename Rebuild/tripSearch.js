// Talks to the backend /trips/* endpoints. No bus logic lives in the frontend any more:
// the server decides which trips run from A to B (A before B inside the same trip).
const API = import.meta.env.VITE_API_BASE || "/api";

async function getJson(path) {
  const res = await fetch(`${API}${path}`);
  if (!res.ok) throw new Error(`${path} -> ${res.status}`);
  return res.json();
}

export const fetchStopList = () => getJson("/trips/stops/list");
export const fetchDestinations = (from) => getJson(`/trips/destinations?from_stop=${encodeURIComponent(from)}`);
export const searchTrips = (from, to) =>
  getJson(`/trips/search?from_stop=${encodeURIComponent(from)}&to_stop=${encodeURIComponent(to)}`);

// Route-map popup expects [{ stop, arrival_time }]
export async function fetchTrip(tripId) {
  const t = await getJson(`/trips/${encodeURIComponent(tripId)}`);
  return (t.stops || []).map((s) => ({ stop: s.stop, arrival_time: s.time }));
}

// Quick-route buttons: origin display name per old stop id
export const QR_FROM = {
  nechiphuzhoor: "Nechiphuzhoor",
  valavoor: "Valavoor",
  pala: "Pala",
  iiit_kottayam_gate: "IIITK Gate",
};

const pad2 = (n) => String(n).padStart(2, "0");

// search results -> the card objects BusCard already knows how to render
export function toDepartures(results, now, toName) {
  const isWeekend = now.getDay() === 0 || now.getDay() === 6;
  return (results || [])
    .map((r) => {
      const [h, m] = r.departs.split(":").map(Number);
      const depAt = new Date(now);
      depAt.setHours(h, m, 0, 0);
      const isNextDay = depAt.getTime() < now.getTime() - 5 * 60000;
      if (isNextDay) depAt.setDate(depAt.getDate() + 1);

      const isPrivate = (r.bus_class || "").toLowerCase() === "private";
      const towards = r.terminus && r.terminus.toLowerCase() !== (r.to_stop || "").toLowerCase()
        ? `towards ${r.terminus}` : null;
      return {
        _key: r.trip_id,
        tripId: r.trip_id,
        time: r.departs,
        operator: r.operator,
        type: isPrivate ? "private" : "ksrtc",
        busClass: isPrivate ? null : r.bus_class,
        destination: toName || r.to_stop,
        note: towards,
        depAt,
        msLeft: depAt.getTime() - now.getTime(),
        isNextDay,
        twinCityNotice: r.nearby ? `Near by: ${r.to_stop} (Twin City to ${toName})` : null,
        isWeekendNoService: Boolean(r.via_gate && r.operator === "KSRTC" && isWeekend),
        searchDest: r.to_stop,
        searchETA: r.arrives,
      };
    })
    .sort((a, b) => a.msLeft - b.msLeft);
}
