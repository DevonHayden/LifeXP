import "@fontsource/barlow/400.css";
import "@fontsource/barlow/500.css";
import "@fontsource/barlow/600.css";
import "@fontsource/barlow-condensed/600.css";
import "@fontsource/barlow-condensed/700.css";
import { useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import App from "../src/App.jsx";
import "../src/styles.css";
import "./preview.css";
import { createSampleApi } from "./sampleApi.js";

function Preview() {
  const [visit, setVisit] = useState({ number: 1, newPlayer: true });
  const api = useMemo(() => createSampleApi(visit), [visit]);
  const restart = (newPlayer) => setVisit({ number: visit.number + 1, newPlayer });
  return (
    <>
      <App key={visit.number} api={api} />
      <p className="note">
        Preview. Nothing is saved. Start as
        <button onClick={() => restart(true)}>a new player</button>
        <button onClick={() => restart(false)}>a player at level 3</button>
      </p>
    </>
  );
}

createRoot(document.getElementById("root")).render(<Preview />);
