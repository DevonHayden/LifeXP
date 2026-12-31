import { useEffect, useLayoutEffect, useRef, useState } from "react";

// Each step makes one part of the page flash: the part with the same data-tour name.
// The player clicks it, and then its text box opens. On an "action" step the click
// does something by itself, so the tour moves on without a box.
const STEPS = {
  level: { target: "level", hint: "Select your level", title: "Your level", text: "Finished quests fill this bar. Full bar, new level. Each level demands more than the last.", next: "character" },
  character: { target: "character", hint: "Select your character", title: "This is you", text: "Today's progress. Your best streak. Your coins. All tracked.", next: "add" },
  add: { target: "add", hint: "Select Add a quest", action: true },
  form: { target: "form", title: "Define the quest", text: "Pick an activity or write one. Then rank it. A higher rank pays more XP and costs more to miss. No ideas? Open Ready-made log.", next: null },
  quest: { hint: "Select your quest", title: "Quest logged", text: "Blue is what you gain. Red is what you lose. Do it in real life, then choose Done. Deadline: the end of the next day.", next: "shop" },
  shop: { target: "nav-shop", hint: "Open the Shop", action: true },
  wolf: { target: "wolf", hint: "Select the wolf", title: "Spend coins here", text: "Coins buy characters, shirts and backgrounds. The wolf costs 300. Earn it.", next: "badges" },
  badges: { target: "nav-badges", hint: "Open Badges", action: true },
  payday: { target: "payday", hint: "Select Payday!", title: "Proof of work", text: "Badges record what you have done. Some unlock items. Go to work on 10 days, and you get a 2X token: twice the XP for 24 hours.", next: "home" },
  home: { target: "nav-home", hint: "Return Home", action: true },
  end: { title: "Introduction complete", text: "You are free to go. Your quests are waiting.", next: "finish" },
};
const PAGE_STEPS = { shop: ["shop", "wolf"], badges: ["badges", "payday"], home: ["home", "end"] };
const GAP = 14;

/** Beside the target if there's room, then under or over it, and otherwise on top of it. */
function place(spot, box, atTop) {
  const { innerWidth: width, innerHeight: height } = window;
  const fit = (value, size, limit) => Math.max(GAP, Math.min(value, limit - size - GAP));
  if (!spot) return { left: (width - box.width) / 2, top: (height - box.height) / 2 };
  const middle = fit(spot.left + spot.width / 2 - box.width / 2, box.width, width);
  const right = spot.left + spot.width + GAP, left = spot.left - GAP - box.width;
  const under = spot.top + spot.height + GAP, over = spot.top - GAP - box.height;
  const inBottomMenu = under > height;
  if (inBottomMenu) return { left: middle, top: over };
  if (right + box.width + GAP <= width) return { left: right, top: fit(spot.top, box.height, height) };
  if (left >= GAP) return { left, top: fit(spot.top, box.height, height) };
  if (under >= GAP && under + box.height + GAP <= height) return { left: middle, top: under };
  if (over >= GAP) return { left: middle, top: over };
  // Too tall to sit beside: stay clear of the form's first fields, or of the phone's menu.
  return { left: middle, top: atTop ? GAP : height - box.height - 76 };
}

export default function Tour({ username, quests, page, replay, onFinish }) {
  const [name, setName] = useState("level");
  const [opened, setOpened] = useState(null); // the step whose flashing part was clicked
  const [closed, setClosed] = useState(false); // the form's box was put away
  const [view, setView] = useState(null); // where the ring and the text box are
  const tour = useRef(null), box = useRef(null), ring = useRef(null);
  const before = useRef(quests);
  const step = STEPS[name];
  const reading = !step.hint || opened === name;
  const hidden = name === "form" && closed;
  const added = quests.find((quest) => !before.current.some((old) => old.id === quest.id));
  const shown = added ?? quests[0];

  function find() {
    if (name === "quest") return shown ? document.querySelector(`[data-quest="${shown.id}"]`) : null;
    return step.target ? document.querySelector(`[data-tour="${step.target}"]`) : null;
  }

  // Move on when the player has done what the step asked.
  useEffect(() => { if (added && (name === "add" || name === "form")) setName("quest"); }, [added, name]);
  useEffect(() => { if (PAGE_STEPS[name]?.[0] === name && page === name) setName(PAGE_STEPS[name][1]); }, [name, page]);

  // Bring the part into view only if it's off the screen, so the page doesn't jump around.
  useLayoutEffect(() => {
    const target = find();
    const folded = target?.closest("details:not([open])");
    if (folded) folded.open = true;
    target?.scrollIntoView?.({ block: name === "form" ? "start" : "nearest", behavior: "smooth" });
  }, [name]);

  useLayoutEffect(() => {
    if (name === "form") return; // the form puts the keyboard in its first field
    (reading ? box.current.querySelector(".primary") : step.action ? find() : ring.current)?.focus({ preventScroll: true });
  }, [name, reading]);

  // Follow the target while the page scrolls or changes size.
  useEffect(() => {
    let frame;
    function follow() {
      if (!tour.current) return;
      const form = document.querySelector('[data-tour="form"]');
      if (name === "add" && form) { setClosed(false); return setName("form"); }
      if (name === "form" && !form && !added) return setName("add");
      const rect = find()?.getBoundingClientRect();
      const spot = rect && { left: rect.left - 6, top: rect.top - 6, width: rect.width + 12, height: rect.height + 12 };
      const latest = { spot, box: box.current && place(spot, box.current.getBoundingClientRect(), name === "form") };
      setView((current) => (JSON.stringify(current) === JSON.stringify(latest) ? current : latest));
      frame = requestAnimationFrame(follow);
    }
    follow();
    return () => cancelAnimationFrame(frame);
  }, [name, added]);

  // Only the tour, and the part a step asks the player to use, can be clicked.
  useEffect(() => {
    function guard(event) {
      if (tour.current.contains(event.target) || ((step.action || name === "form") && find()?.contains(event.target))) return;
      event.preventDefault();
      event.stopPropagation();
    }
    document.addEventListener("click", guard, true);
    return () => document.removeEventListener("click", guard, true);
  }, [name]);

  const leave = replay && name !== "end" && <button onClick={onFinish}>Leave tour</button>;
  // Someone who already has quests doesn't have to add another.
  const skip = name === "add" && before.current.length > 0 && <button onClick={() => setName("quest")}>Skip</button>;

  return (
    <div className="tour" ref={tour}>
      {view?.spot && !hidden && (reading || step.action
        ? <div className={reading ? "spot" : "spot flash"} style={view.spot} />
        : null)}
      {step.hint && !step.action && !reading && (
        <button className="spot flash" ref={ring} style={view?.spot} aria-label={step.hint} onClick={() => setOpened(name)} />
      )}
      {name === "end" && <div className="spot none" />}
      {!hidden && (
        <section className={reading ? "speech" : "speech hint-box"} ref={box} role="dialog" aria-label={reading ? step.title : step.hint} style={view?.box ?? undefined}>
          {reading ? (
            <>
              <h2>{name === "end" ? `${step.title}, ${username}` : step.title}</h2>
              <p id="tour-text" aria-live="polite">{step.text}</p>
              <div className="turn">
                {leave}
                <button className="primary" aria-describedby="tour-text"
                  onClick={() => (name === "form" ? setClosed(true) : step.next === "finish" ? onFinish() : setName(step.next))}>
                  {name === "end" ? "Start playing" : name === "form" ? "Got it" : "Next"}
                </button>
              </div>
            </>
          ) : <><p aria-live="polite">{step.hint}</p>{skip}{leave}</>}
        </section>
      )}
    </div>
  );
}
