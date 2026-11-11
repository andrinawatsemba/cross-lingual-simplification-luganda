export const DATA_URL = "/data/approved.json";
export const DEFAULT_LANGUAGE = "lug";
export const LANGUAGES = ["lug", "eng"];

export function emptyCourse() {
  return {
    schemaVersion: 1,
    defaultLanguage: DEFAULT_LANGUAGE,
    languages: [...LANGUAGES],
    modules: [],
  };
}

function text(value) {
  return typeof value === "string" && value.trim() !== "" ? value : null;
}

function approvedField(version, field) {
  if (!version || version.stage !== "approved") return null;
  return text(version[field]);
}

function order(value) {
  const number = Number(value);
  return Number.isFinite(number) ? number : Number.MAX_SAFE_INTEGER;
}

function byOrder(a, b) {
  return a.order - b.order;
}

function keyTerms(value) {
  return Array.isArray(value) ? value.filter((term) => typeof term === "string" && term.trim() !== "") : [];
}

function normalizeLesson(raw, moduleId) {
  const id = text(raw?.id);
  const versions = raw?.versions ?? {};
  const engTitle = approvedField(versions.eng, "title");
  const engText = approvedField(versions.eng, "text");
  const lugTitle = approvedField(versions.lug, "title");
  const lugText = approvedField(versions.lug, "text");
  if (!id || !engTitle || !engText || !lugTitle || !lugText) return null;
  return {
    id,
    moduleId,
    order: order(raw.order),
    keyTerms: keyTerms(raw.keyTerms),
    versions: {
      eng: { title: engTitle, text: engText, stage: "approved" },
      lug: { title: lugTitle, text: lugText, stage: "approved" },
    },
  };
}

function normalizeModule(raw) {
  const id = text(raw?.id);
  const versions = raw?.versions ?? {};
  const engName = approvedField(versions.eng, "name");
  const lugName = approvedField(versions.lug, "name");
  if (!id || !engName || !lugName) return null;
  const lessons = (Array.isArray(raw.lessons) ? raw.lessons : [])
    .map((lesson) => normalizeLesson(lesson, id))
    .filter(Boolean)
    .sort(byOrder);
  if (lessons.length === 0) return null;
  return {
    id,
    order: order(raw.order),
    versions: {
      eng: { name: engName, stage: "approved" },
      lug: { name: lugName, stage: "approved" },
    },
    lessons,
  };
}

export function normalizeCourse(raw) {
  if (!raw || typeof raw !== "object" || !Array.isArray(raw.modules)) return emptyCourse();
  const modules = raw.modules.map(normalizeModule).filter(Boolean).sort(byOrder);
  return {
    schemaVersion: 1,
    defaultLanguage: DEFAULT_LANGUAGE,
    languages: [...LANGUAGES],
    modules,
  };
}

function sameId(a, b) {
  return typeof a === "string" && typeof b === "string" && a.toLowerCase() === b.toLowerCase();
}

export function createContentApi({ fetchImpl, url = DATA_URL } = {}) {
  let current = emptyCourse();
  let pending = null;
  const request = fetchImpl ?? ((resource, options) => globalThis.fetch(resource, options));

  async function load() {
    if (pending) return pending;
    pending = (async () => {
      try {
        const response = await request(url, { headers: { accept: "application/json" } });
        if (!response.ok) return emptyCourse();
        current = normalizeCourse(await response.json());
      } catch {
        current = emptyCourse();
      }
      return current;
    })();
    return pending;
  }

  return {
    load,
    getCourse: () => current,
    getModules: () => current.modules,
    getLessons,
    getModuleById,
    getLessonById,
  };

  function getModuleById(id) {
    return current.modules.find((module) => sameId(module.id, id)) ?? null;
  }

  function getLessons(moduleId) {
    return getModuleById(moduleId)?.lessons ?? [];
  }

  function getLessonById(id) {
    for (const module of current.modules) {
      const lesson = module.lessons.find((entry) => sameId(entry.id, id));
      if (lesson) return lesson;
    }
    return null;
  }
}

export const contentApi = createContentApi();
