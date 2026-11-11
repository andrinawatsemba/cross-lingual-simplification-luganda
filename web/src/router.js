export function parseHash(hash = "") {
  const raw = typeof hash === "string" ? hash : "";
  const path = (raw.startsWith("#") ? raw.slice(1) : raw).split("?")[0];
  const parts = path.split("/").filter(Boolean);
  if (parts.length === 0) return { name: "welcome" };

  const [head, id, extra] = parts;
  const name = head.toLowerCase();
  if (name === "course" && !id) return { name: "home" };
  if (name === "modules" && !id) return { name: "modules" };
  if ((name === "module" || name === "lesson") && id && !extra) {
    return { name, id: decodeSegment(id) };
  }
  return { name: "notFound", hash: raw };
}

export function routeHash(route) {
  switch (route?.name) {
    case "home":
      return "#/course";
    case "modules":
      return "#/modules";
    case "module":
      return idHash("module", route.id);
    case "lesson":
      return idHash("lesson", route.id);
    case "welcome":
    default:
      return "#/";
  }
}

function idHash(screen, id) {
  return `#/${screen}/${encodeURIComponent(String(id ?? "").toLowerCase())}`;
}

function decodeSegment(segment) {
  try {
    return decodeURIComponent(segment);
  } catch {
    return segment;
  }
}
