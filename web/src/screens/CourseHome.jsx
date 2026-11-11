import logo from "../assets/logo.webp";
import aiBrain from "../assets/ai_brain.webp";

import { routeHash } from "../router.js";
import TopBar from "./TopBar.jsx";

export default function CourseHome({ copy, onBack, onSwitchLanguage }) {
  return (
    <>
      <TopBar copy={copy} onBack={onBack} onSwitchLanguage={onSwitchLanguage} />
      <main className="screen">
        <img className="logo logo--compact" src={logo} alt="Soma" />
        <h1 className="brand brand--compact">{copy.brand}</h1>
        <p className="tagline">{copy.homeTagline}</p>
        <img className="hero hero--brain" src={aiBrain} alt="" />
        <h2 className="section">{copy.modulesHeading}</h2>
        <a className="button" href={routeHash({ name: "modules" })}>
          {copy.course}
        </a>
      </main>
    </>
  );
}
