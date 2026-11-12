import { useState } from "react";

// Shows a picture from visuals.js, or a plain colour block when the file is
// missing or fails to load (never a broken-image icon).
export default function Art({ slot, className = "", loading, alt }) {
  const [failed, setFailed] = useState(false);

  if (!slot || failed) {
    return (
      <div
        className={["art-fallback", className].filter(Boolean).join(" ")}
        style={{ background: slot?.fallback ?? "var(--navy)" }}
        aria-hidden="true"
      />
    );
  }

  return (
    <img
      className={["art", className].filter(Boolean).join(" ")}
      src={slot.src}
      width={slot.width}
      height={slot.height}
      alt={alt ?? slot.alt}
      loading={loading}
      decoding="async"
      onError={() => setFailed(true)}
    />
  );
}
