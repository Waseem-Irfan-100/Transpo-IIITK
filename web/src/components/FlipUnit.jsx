import { useEffect, useRef, useState } from "react";
import "./FlipUnit.css";

/**
 * A single mechanical split-flap digit, like a real bus-stand
 * departure board. Pass a single character (0-9 or ":" etc).
 * When `value` changes, it plays a top-down flip from the old
 * character to the new one.
 */
export default function FlipUnit({ value, size = "md" }) {
  const [display, setDisplay] = useState(value);
  const [incoming, setIncoming] = useState(null);
  const [flipping, setFlipping] = useState(false);
  const prevValue = useRef(value);

  useEffect(() => {
    if (value === prevValue.current) return;
    setIncoming(value);
    setFlipping(true);
    const t = setTimeout(() => {
      setDisplay(value);
      setFlipping(false);
      setIncoming(null);
      prevValue.current = value;
    }, 380);
    return () => clearTimeout(t);
  }, [value]);

  return (
    <div className={`flip-unit flip-unit--${size}`}>
      <div className="flip-unit__leaf flip-unit__leaf--static-top">
        <span>{display}</span>
      </div>
      <div className="flip-unit__leaf flip-unit__leaf--static-bottom">
        <span>{display}</span>
      </div>

      {flipping && (
        <>
          <div className="flip-unit__leaf flip-unit__leaf--fold-top">
            <span>{prevValue.current}</span>
          </div>
          <div className="flip-unit__leaf flip-unit__leaf--fold-bottom">
            <span>{incoming}</span>
          </div>
        </>
      )}
      <div className="flip-unit__hinge" />
    </div>
  );
}
