import "@fontsource/barlow/400.css";
import "@fontsource/barlow/500.css";
import "@fontsource/barlow/600.css";
import "@fontsource/barlow-condensed/600.css";
import "@fontsource/barlow-condensed/700.css";
import { createRoot } from "react-dom/client";
import App from "../src/App.jsx";
import "../src/styles.css";
import "./preview.css";
import { createSampleApi } from "./sampleApi.js";

createRoot(document.getElementById("root")).render(<App api={createSampleApi()} />);
