import logo from "../assets/logo.webp";
import teacher from "../assets/teacher.webp";

import { routeHash } from "../router.js";

export default function Welcome({ copy }) {
  return (
    <main className="screen screen--welcome">
      <img className="logo" src={logo} alt="Soma" />
      <h1 className="brand">{copy.brand}</h1>
      <p className="tagline">{copy.welcomeTagline}</p>
      <img className="hero hero--teacher" src={teacher} alt="" />
      <a className="button" href={routeHash({ name: "home" })}>
        {copy.start}
      </a>
    </main>
  );
}
