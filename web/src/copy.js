export const LANGUAGES = ["lug", "eng"];
export const DEFAULT_LANGUAGE = "lug";

const SHARED = {
  brand: "SOMA",
  welcomeTagline: "yiga mululimi lwo",
  start: "tugende tusome",
  homeTagline: "knowledge is power (Okumanya Manyi)",
  course: "Artificial Intelligence (amagezi agakolebwa Kompyuta)",
  modulesHeading: "emisomo",
  preparing: "Amasomo gategekebwa",
};

export const copy = {
  lug: {
    ...SHARED,
    back: "Emabega",
    finish: "Maliriza essomo",
    startFresh: "Tandika obuggya",
    confirmFresh: "Yee, tandika buggya",
    cancel: "Sazaamu",
    clearNote: "Kino kijja okusiimuula by’otuseeko ku kyuma kino.",
    switchTo: "English",
  },
  eng: {
    ...SHARED,
    back: "Back",
    finish: "Finish lesson",
    startFresh: "Start fresh",
    confirmFresh: "Yes, start fresh",
    cancel: "Cancel",
    clearNote: "This clears your progress on this device.",
    switchTo: "Luganda",
  },
};

export function copyFor(lang) {
  return copy[lang] ?? copy[DEFAULT_LANGUAGE];
}

export function nextLanguage(lang) {
  return lang === "lug" ? "eng" : "lug";
}
