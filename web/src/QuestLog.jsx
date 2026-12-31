import { useRef, useState } from "react";
import AddQuest from "./AddQuest.jsx";
import Icon from "./Icon.jsx";
import QuestCard from "./QuestCard.jsx";
import { VIEWS } from "./Rating.jsx";
import { formatDate } from "./format.js";

export default function QuestLog({ game, choices, busy, onAdd, ...actions }) {
  const [adding, setAdding] = useState(false);
  const [view, setView] = useState(VIEWS[0]);
  const section = useRef(null);
  const { quests, date } = game;
  // Yesterday's finished quests can still be undone, but stay out of the way.
  const finished = quests.filter((quest) => quest.date < date && quest.result);
  const today = quests.filter((quest) => quest.date <= date && !finished.includes(quest))
    .sort((a, b) => Boolean(a.result) - Boolean(b.result));
  const later = quests.filter((quest) => quest.date > date);
  const groups = [
    ["Repeating", today.filter((quest) => quest.plan_id)],
    ["One time", today.filter((quest) => !quest.plan_id)],
  ].filter(([, list]) => list.length);

  async function add(quest) {
    if (await onAdd(quest)) setAdding(false);
  }

  function handleKeys(event) {
    const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    if (!step || event.target.tagName !== "BUTTON" || !event.target.closest("[data-quest]")) return;
    event.preventDefault();
    const cards = [...section.current.querySelectorAll("[data-quest]")].filter((card) => card.querySelector("button:enabled"));
    const current = cards.indexOf(event.target.closest("[data-quest]"));
    cards[current + step]?.querySelector("button:enabled").focus();
  }

  const cards = (list) => (
    <ul>
      {list.map((quest) => <QuestCard key={`${quest.id} ${quest.date}`} quest={quest} today={date} view={view} busy={busy} {...actions} />)}
    </ul>
  );

  return (
    <section className="log" ref={section} onKeyDown={handleKeys}>
      <div className="log-head">
        <div>
          <h2>Quest log</h2>
          <p>{formatDate(date)}</p>
        </div>
        <div className="views" role="group" aria-label="Show ratings as">
          {VIEWS.map((option) => (
            <button key={option} aria-pressed={view === option} onClick={() => setView(option)}>{option}</button>
          ))}
        </div>
        <button className="primary" aria-expanded={adding} onClick={() => setAdding(!adding)}><Icon name="plus" />Add a quest</button>
      </div>
      {adding && <AddQuest choices={choices} today={date} view={view} busy={busy} onAdd={add} onClose={() => setAdding(false)} />}
      {groups.map(([title, list]) => (
        <section key={title}><h3>{title}</h3>{cards(list)}</section>
      ))}
      {!today.length && !adding && <p className="empty">{later.length ? "Nothing left for today." : "Your quest log is empty. Add something you do in a normal day."}</p>}
      {[["Coming up", later], ["Yesterday", finished]].map(([title, list]) => list.length > 0 && (
        <details key={title}><summary>{title} <span>{list.length}</span></summary>{cards(list)}</details>
      ))}
    </section>
  );
}
