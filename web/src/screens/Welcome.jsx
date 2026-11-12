import Art from "../Art.jsx";
import visuals from "../visuals.js";
import { routeHash } from "../router.js";

export default function Welcome({ copy }) {
  return (
    <main className="screen screen--welcome">
      <section className="welcome-card">
        <Art slot={visuals.logo} className="logo" />
        <h1 className="brand">{copy.brand}</h1>
        <p className="tagline">{copy.welcomeTagline}</p>
      </section>
      <Art slot={visuals["welcome-hero"]} className="hero hero--welcome" loading="eager" />
      <a className="button" href={routeHash({ name: "home" })}>
        {copy.start}
      </a>
    </main>
  );
}
