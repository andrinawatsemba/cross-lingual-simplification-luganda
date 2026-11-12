// One place for every picture in the learner site.
// Files are prepared by src/prepare_visuals.py from web/art-originals/.
// To swap an image, keep the file name and rerun that script.

const visuals = {
  logo: {
    file: "logo.png",
    role: "Soma logo in the welcome hero (navy surfaces only)",
    width: 512,
    height: 512,
    maxKB: 260,
    alt: "Soma logo: a circuit-board face with the letters AI beside a gold map of Africa",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/logo.png", import.meta.url).href,
  },
  "logo-topbar": {
    file: "logo-topbar.png",
    role: "Small logo in the navy top bar",
    width: 96,
    height: 96,
    maxKB: 20,
    alt: "",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/logo-topbar.png", import.meta.url).href,
  },
  "welcome-hero": {
    file: "welcome-hero.webp",
    role: "Picture on the welcome screen",
    width: 1000,
    height: 1000,
    maxKB: 130,
    alt: "A family and a friendly robot reading together beneath a map of Africa",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/welcome-hero.webp", import.meta.url).href,
  },
  "course-home": {
    file: "course-home.webp",
    role: "Picture at the top of course home",
    width: 1000,
    height: 1000,
    maxKB: 130,
    alt: "An open book with a glowing network shaped like a brain",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/course-home.webp", import.meta.url).href,
  },
  "module-1-cover": {
    file: "module-1-cover.webp",
    role: "Cover on the module 1 card",
    width: 800,
    height: 800,
    maxKB: 130,
    alt: "Two hands holding a glowing lightbulb made of connected dots",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/module-1-cover.webp", import.meta.url).href,
  },
  "module-2-cover": {
    file: "module-2-cover.webp",
    role: "Cover on the module 2 card",
    width: 800,
    height: 800,
    maxKB: 130,
    alt: "A small friendly robot sorting shapes into four baskets",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/module-2-cover.webp", import.meta.url).href,
  },
  "module-3-cover": {
    file: "module-3-cover.webp",
    role: "Cover on the module 3 card",
    width: 800,
    height: 800,
    maxKB: 130,
    alt: "A gold bird flying above a pen with stars and shapes",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/module-3-cover.webp", import.meta.url).href,
  },
  "not-available": {
    file: "not-available.webp",
    role: "Picture on the not-available screen and empty state",
    width: 600,
    height: 600,
    maxKB: 100,
    alt: "An open book with a glowing lantern and a question mark",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/not-available.webp", import.meta.url).href,
  },
  favicon: {
    file: "favicon.png",
    role: "Browser tab icon, linked from index.html",
    width: 64,
    height: 64,
    maxKB: 20,
    alt: "",
    fallback: "#0C2334",
    src: new URL("./assets/visuals/favicon.png", import.meta.url).href,
  },
};

export default visuals;

const COVERS = { m1: "module-1-cover", m2: "module-2-cover", m3: "module-3-cover" };

export function moduleCover(moduleId) {
  const key = String(moduleId ?? "").trim().toLowerCase();
  return visuals[COVERS[key]] ?? null;
}
