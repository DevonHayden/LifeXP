import { useEffect, useLayoutEffect, useRef, useState } from "react";

// Each step points at the part of the page marked with the same data-tour name.
// On an "action" step the player moves on by using that part themselves.
const STEPS = {
  level: { target: "level", title: "Your level", text: "Finished quests fill this bar. Full bar, new level. Each level demands more than the last.", next: "character" },
  character: { target: "character", title: "This is you", text: "Today's progress. Your best streak. Your coins. All tracked.", next: "add" },
  add: { target: "add", title: "First assignment", text: "Pick something you will actually do. Choose Add a quest.", action: true, next: "quest" },
  form: { target: "form", title: "Define the quest", text: "Select an activity or write one. Then set its size. Bigger quests pay more XP. They also cost more to miss. Choose Add quest to confirm.", action: true },
  quest: { title: "Quest logged", text: "Blue is what you gain. Red is what you lose. Do it in real life, then choose Done. Deadline: the end of the next day.", next: "shop" },
  shop: { target: "nav-shop", title: "Next, the shop", text: "Open it.", action: true },
  characters: { target: "character", within: ".shop", title: "Spend coins here", text: "Change your character at any time. Shirts are below. The wolf costs 300 coins.", next: "home" },
  home: { target: "nav-home", title: "Return", text: "Open Home.", action: true },
  end: { title: "Introduction complete", text: "You are free to go. Your quests are waiting.", next: "finish" },
};
const GAP = 14;

/** Beside the target if there's room, then under or over it, and otherwise on top of it. */
function place(spot, box, atTop) {
  const { innerWidth: width, innerHeight: height } = window;
  const fit = (value, size, limit) => Math.max(GAP, Math.min(value, limit - size - GAP));
  if (!spot) return { left: (width - box.width) / 2, top: (height - box.height) / 2 };
  const middle = fit(spot.left + spot.width / 2 - box.width / 2, box.width, width);
  const right = spot.left + spot.width + GAP, left = spot.left - GAP - box.width;
  const under = spot.top + spot.height + GAP, over = spot.top - GAP - box.height;
  if (right + box.width + GAP <= width) return { left: right, top: fit(spot.top, box.height, height) };
  if (left >= GAP) return { left, top: fit(spot.top, box.height, height) };
  if (under >= GAP && under + box.height + GAP <= height) return { left: middle, top: under };
  if (over >= GAP) return { left: middle, top: over };
  // Too tall to sit beside: stay clear of the form's first fields, or of the phone's menu.
  return { left: middle, top: atTop ? GAP : height - box.height - 76 };
}

export default function Tour({ username, quests, page, replay, onFinish }) {
  const [name, setName] = useState("level");
  const [view, setView] = useState(null); // where the spotlight and the text box are
  const box = useRef(null);
  const before = useRef(quests);
  const step = STEPS[name];
  const added = quests.find((quest) => !before.current.some((old) => old.id === quest.id));
  const shown = added ?? quests[0];
  // Someone who already has quests doesn't have to add another.
  const mustAct = step.action && !(name === "add" && before.current.length);

  function find() {
    if (name === "quest") return shown ? document.querySelector(`[data-quest="${shown.id}"]`) : null;
    return step.target ? document.querySelector(`${step.within ?? ""} [data-tour="${step.target}"]`) : null;
  }

  // Move on when the player has done what the step asked.
  useEffect(() => { if (added && (name === "add" || name === "form")) setName("quest"); }, [added, name]);
  useEffect(() => {
    if (name === "shop" && page === "shop") setName("characters");
    if (name === "home" && page === "home") setName("end");
  }, [name, page]);

  useLayoutEffect(() => {
    const target = find();
    const closed = target?.closest("details:not([open])");
    if (closed) closed.open = true;
    target?.scrollIntoView?.({ block: name === "form" ? "start" : "center" });
    if (name === "form") return; // the form puts the keyboard in its first field
    (mustAct ? target : box.current.querySelector(".primary"))?.focus({ preventScroll: true });
  }, [name]);

  // Follow the target while the page scrolls or changes size.
  useEffect(() => {
    let frame;
    function follow() {
      if (!box.current) return;
      const form = document.querySelector('[data-tour="form"]');
      if (name === "add" && form) return setName("form");
      if (name === "form" && !form && !added) return setName("add");
      const rect = find()?.getBoundingClientRect();
      const spot = rect && { left: rect.left - 6, top: rect.top - 6, width: rect.width + 12, height: rect.height + 12 };
      const latest = { spot, box: place(spot, box.current.getBoundingClientRect(), name === "form") };
      setView((current) => (JSON.stringify(current) === JSON.stringify(latest) ? current : latest));
      frame = requestAnimationFrame(follow);
    }
    follow();
    return () => cancelAnimationFrame(frame);
  }, [name, added]);

  // Only the text box, and the part an action step points at, can be used.
  useEffect(() => {
    function guard(event) {
      if (box.current.contains(event.target) || (step.action && find()?.contains(event.target))) return;
      event.preventDefault();
      event.stopPropagation();
    }
    document.addEventListener("click", guard, true);
    return () => document.removeEventListener("click", guard, true);
  }, [name]);

  return (
    <div className="tour">
      <div className={view?.spot ? "spot" : "spot none"} style={view?.spot} />
      <section className="speech" ref={box} role="dialog" aria-label={step.title} style={view?.box}>
        <h2>{name === "end" ? `${step.title}, ${username}` : step.title}</h2>
        <p id="tour-text" aria-live="polite">{step.text}</p>
        <div className="turn">
          {replay && name !== "end" && <button onClick={onFinish}>Leave tour</button>}
          {!mustAct && (
            <button className="primary" aria-describedby="tour-text" onClick={() => (step.next === "finish" ? onFinish() : setName(step.next))}>
              {name === "end" ? "Start playing" : "Next"}
            </button>
          )}
        </div>
      </section>
    </div>
  );
}
