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

function sameId(a, b) {
  return typeof a === "string" && typeof b === "string" && a.toLowerCase() === b.toLowerCase();
}

// Turns a parsed hash plus approved course data into the screen to show.
// A missing module or lesson never resolves to content: it becomes notAvailable.
export function resolveRoute(course, route) {
  if (!route || route.name === "welcome") return { name: "welcome" };
  if (route.name === "home" || route.name === "modules") return route;

  const modules = Array.isArray(course?.modules) ? course.modules : [];
  if (route.name === "module") {
    const module = modules.find((entry) => sameId(entry.id, route.id));
    return module ? { name: "module", module } : { name: "notAvailable" };
  }
  if (route.name === "lesson") {
    for (const module of modules) {
      const lesson = module.lessons.find((entry) => sameId(entry.id, route.id));
      if (lesson) return { name: "lesson", module, lesson };
    }
    return { name: "notAvailable" };
  }
  return { name: "notAvailable" };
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
