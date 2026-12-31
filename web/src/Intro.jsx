import { useEffect, useRef, useState } from "react";
import Avatar from "./Avatar.jsx";
import { Flame } from "./Icon.jsx";
import Rating from "./Rating.jsx";

// What the machine says, and the picture beside it. Keep its lines short and flat.
// Add, remove or reorder slides here.
const SLIDES = [
  {
    text: "Everything you do has value. No one was keeping score. I am. Classes, shifts and chores are now quests.",
    picture: <div className="sample"><Rating rating={3} rank="C" view="Ranks" /><b>Go to class</b><b className="streak"><Flame />4</b></div>,
  },
  {
    text: "Complete quests. Gain XP and coins. Level up.",
    picture: <div className="sample tall"><b className="big">Level 2</b><div className="bar"><span style={{ width: "72%" }} /></div><p className="tags"><span className="gain">+30 XP</span><span className="coins">+15 coins</span></p></div>,
  },
  {
    text: "Miss one, and XP is removed. I do keep count. Your level is safe. If plans change, cancel the quest and lose nothing.",
    picture: <div className="sample"><p className="tags"><span className="loss">−15 XP if missed</span></p></div>,
  },
  {
    text: "Repeat a quest, and its streak grows. Miss it once, and the streak returns to zero.",
    picture: <div className="sample"><b className="streak huge"><Flame />7</b></div>,
  },
  {
    text: "Coins buy upgrades. Shirts are cheap. The wolf is 300. Earn it.",
    picture: <div className="looks"><Avatar character="man" top="tee" /><Avatar character="man" top="tank" /><Avatar character="wolf" /></div>,
  },
];
const LETTER_TIME = 22;
const WELCOME_TIME = 3500;

/** The machine itself: a lit core inside turning rings. */
export function Core() {
  return (
    <svg className="core-machine" viewBox="-100 -100 200 200" aria-hidden="true">
      <circle r="92" className="ring" />
      <g className="turning"><path d="M0-78A78 78 0 0 1 78 0M0 78A78 78 0 0 1-78 0" /></g>
      <g className="turning back"><path d="M44-44A62 62 0 0 1 44 44M-44 44A62 62 0 0 1-44-44" /></g>
      <circle r="38" className="glow" />
      <path className="iris" d="M-30 0Q0-24 30 0Q0 24-30 0Z" />
      <circle r="8" className="pupil" />
    </svg>
  );
}

/** Text that types itself out. Screen readers get the whole line at once. */
export function Typed({ text }) {
  const [length, setLength] = useState(0);
  useEffect(() => {
    if (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) return setLength(text.length);
    const timer = setInterval(() => setLength((current) => {
      if (current >= text.length) clearInterval(timer);
      return current + 1;
    }), LETTER_TIME);
    return () => clearInterval(timer);
  }, [text]);
  return (
    <p className="typed">
      <span className="sr" aria-live="polite">{text}</span>
      <span aria-hidden="true">{text.slice(0, length)}<span className="unseen">{text.slice(length)}</span></span>
    </p>
  );
}

function Username({ player, message, busy, onSubmit }) {
  const [username, setUsername] = useState(player.username ?? "");
  return (
    <form onSubmit={(event) => { event.preventDefault(); onSubmit(username); }}>
      <Typed text="New user detected. State your name." />
      <label>
        Username
        <input value={username} maxLength={20} required autoFocus autoComplete="nickname" onChange={(event) => setUsername(event.target.value)} />
      </label>
      <p className="problem" role="status">{message}</p>
      <button className="primary" disabled={busy || !username.trim()}>Continue</button>
    </form>
  );
}

export default function Intro({ player, message, busy, nameIsSet, onUsername, onDone, onLeave }) {
  const [stage, setStage] = useState(nameIsSet ? 0 : "username"); // "username", a slide number, or "welcome"
  const pressed = useRef(null);
  const slide = SLIDES[stage];

  const next = () => setStage(stage + 1 < SLIDES.length ? stage + 1 : "welcome");
  const back = () => setStage(Math.max(0, stage - 1));

  useEffect(() => {
    if (stage !== "welcome") return;
    const timer = setTimeout(onDone, WELCOME_TIME);
    return () => clearTimeout(timer);
  }, [stage]);

  useEffect(() => {
    if (!slide) return;
    const turn = (event) => (event.key === "ArrowRight" ? next() : event.key === "ArrowLeft" && back());
    window.addEventListener("keydown", turn);
    return () => window.removeEventListener("keydown", turn);
  }, [stage]);

  // A tap or a swipe to the left goes forward. A swipe to the right goes back.
  function release(event) {
    if (!slide || pressed.current === null || event.target.closest("button")) return;
    const distance = event.clientX - pressed.current;
    pressed.current = null;
    if (distance > 40) back();
    else if (distance < -40 || Math.abs(distance) < 10) next();
  }

  if (stage === "welcome") {
    return (
      <main className="intro welcome">
        <h1>Welcome, {player.username}. <span>Begin.</span></h1>
        <Avatar character={player.character} top={player.top} />
        <button className="primary" autoFocus onClick={onDone}>Enter LifeXP</button>
      </main>
    );
  }

  return (
    <main className={`intro ${slide ? "slides" : ""}`} onPointerDown={(event) => { pressed.current = event.clientX; }} onPointerUp={release}>
      {onLeave && <button className="leave" onClick={onLeave}>Leave</button>}
      <div className="scene">
        <Core />
        {slide && <div className="picture-beside" key={stage} aria-hidden="true">{slide.picture}</div>}
      </div>
      <section className="speech" aria-label="Introduction">
        {slide ? (
          <>
            <Typed key={stage} text={slide.text} />
            <div className="turn">
              <button onClick={back} disabled={stage === 0}>Back</button>
              <span role="img" aria-label={`Slide ${stage + 1} of ${SLIDES.length}`}>{SLIDES.map((_, index) => <i key={index} className={index === stage ? "here" : ""} />)}</span>
              <button className="primary" autoFocus onClick={next}>Next</button>
            </div>
          </>
        ) : (
          <Username player={player} message={message} busy={busy} onSubmit={async (username) => { if (await onUsername(username)) setStage(0); }} />
        )}
      </section>
    </main>
  );
}
