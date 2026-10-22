import { useCallback, useEffect, useRef, useState } from "react";
import { flushSync } from "react-dom";

// The single owner of window.history. Pages, tabs and popups each get an entry so
// the phone's Back button walks back through them instead of closing the app.
//
// When a popup is closed from inside the app we remove its entry with
// history.back(), which completes asynchronously. Any push requested meanwhile is
// queued until that back lands, and the popstate it causes is not reported to
// listeners (React already shows the right screen).

const listeners = new Set();
let pendingBacks = 0;
let queued = [];

const currentState = () => window.history.state || {};

// We restore scroll ourselves, after the previous screen has rendered; the browser's
// own restoration jumps the page before React updates, which looks jerky.
if ("scrollRestoration" in window.history) window.history.scrollRestoration = "manual";

window.addEventListener("popstate", (e) => {
  if (pendingBacks > 0) {
    pendingBacks--;
    if (pendingBacks === 0) {
      const run = queued;
      queued = [];
      run.forEach((fn) => fn());
    }
    return;
  }
  const s = e.state || {};
  const update = () => {
    flushSync(() => listeners.forEach((cb) => cb(s)));
    if (typeof s.scrollY === "number") window.scrollTo(0, s.scrollY);
  };
  // Animate to the previous screen (styles in styles/global.css); plain swap where unsupported.
  // hasUAVisualTransition: the browser already animated a back-swipe gesture; don't animate twice.
  if (!document.startViewTransition || e.hasUAVisualTransition || document.visibilityState !== "visible") return update();
  document.documentElement.dataset.nav = "back";
  document.startViewTransition(update).finished.finally(() => delete document.documentElement.dataset.nav);
});

const whenSettled = (fn) => (pendingBacks > 0 ? queued.push(fn) : fn());

// update(currentState) returns the new entry, or null to skip.
export function pushEntry(update) {
  whenSettled(() => {
    const cur = currentState();
    const next = update(cur);
    if (!next) return;
    window.history.replaceState({ ...cur, scrollY: window.scrollY }, ""); // so Back returns here
    window.history.pushState(next, "");
  });
}

export function replaceEntry(update) {
  whenSettled(() => {
    const next = update(currentState());
    if (next) window.history.replaceState(next, "");
  });
}

// Silently drop the top entry, but only if isMine(topState) says it is ours.
function popEntry(isMine) {
  whenSettled(() => {
    if (!isMine(currentState())) return;
    pendingBacks++;
    window.history.back();
  });
}

// cb(state) runs when the user presses Back (or Forward).
export function onBack(cb) {
  listeners.add(cb);
  return () => listeners.delete(cb);
}

let nextOverlayId = 0;

// While `open` is true, Back calls close() instead of leaving the page.
export function useBackClose(open, close) {
  const closeRef = useRef(close);
  closeRef.current = close;

  useEffect(() => {
    if (!open) return;
    const id = `o${++nextOverlayId}`;
    pushEntry((cur) => ({ ...cur, overlays: [...(cur.overlays || []), id] }));
    let closedByBack = false;
    const off = onBack((s) => {
      if ((s.overlays || []).includes(id)) return;
      closedByBack = true;
      closeRef.current();
    });
    return () => {
      off();
      if (!closedByBack) popEntry((cur) => (cur.overlays || []).at(-1) === id);
    };
  }, [open]);
}

// useState for an in-page tab: each change is a history entry, so Back returns
// to the previous tab. `key` must be unique among components mounted together.
export function useHistoryState(key, initial) {
  const [value, setValue] = useState(() => currentState()[key] ?? initial);
  const valueRef = useRef(value);
  valueRef.current = value;

  useEffect(() => onBack((s) => setValue(s[key] ?? initial)), [key, initial]);

  const set = useCallback((v) => {
    if (v === valueRef.current) return;
    valueRef.current = v;
    pushEntry((cur) => ({ ...cur, [key]: v }));
    setValue(v);
  }, [key]);

  return [value, set];
}
