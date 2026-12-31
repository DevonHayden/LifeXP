import { useEffect, useRef, useState } from "react";
import AddQuest from "./AddQuest.jsx";
import QuestRow from "./QuestRow.jsx";
import { VIEWS } from "./Rating.jsx";
import Scene from "./Scene.jsx";
import { api as realApi } from "./api.js";
import { formatDate, signed } from "./format.js";

function resultMessage(before, after, quest, result) {
  if (after.player.level > before.player.level) return `Level up! You reached level ${after.player.level}.`;
  if (result === "done") return `${quest.name} done: +${quest.xp_gained} XP and ${quest.coins} coins.`;
  return `${quest.name} cancelled. You didn't lose any XP.`;
}

function missedMessage(missed) {
  const xp = missed.reduce((total, entry) => total + entry.xp, 0);
  return `You missed ${missed.length === 1 ? "a quest" : `${missed.length} quests`}: ${xp ? `${signed(xp)} XP` : "no XP lost"}.`;
}

export default function App({ api = realApi }) {
  const [game, setGame] = useState(null);
  const [choices, setChoices] = useState(null);
  const [view, setView] = useState("Both");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [adding, setAdding] = useState(false);
  const list = useRef(null);
  const nextFocus = useRef(null);

  // Send one change, show the updated game, then say what happened.
  async function change(request, describe) {
    setBusy(true);
    try {
      const after = await request();
      setGame(after);
      setMessage(describe(after));
      return true;
    } catch (problem) {
      setMessage(problem.message);
      return false;
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    async function open() {
      try {
        const [options, opened] = await Promise.all([api.choices(), api.open()]);
        setChoices(options);
        setGame(opened);
        if (opened.just_missed.length) setMessage(missedMessage(opened.just_missed));
      } catch (problem) {
        setMessage(problem.message);
      }
    }
    // Coming back to the tab checks again, since the day may have changed.
    const reopen = () => document.visibilityState === "visible" && open();
    open();
    document.addEventListener("visibilitychange", reopen);
    return () => document.removeEventListener("visibilitychange", reopen);
  }, [api]);

  // Buttons are off while saving, so put the keyboard back once they return.
  useEffect(() => {
    if (busy || !nextFocus.current) return;
    list.current?.querySelector(`[data-quest="${nextFocus.current}"] button`)?.focus();
    nextFocus.current = null;
  }, [busy]);

  if (!game || !choices) {
    return <main><p className="message" role="status">{message || "Loading your quests"}</p></main>;
  }

  const { player, quests, history, date } = game;
  const groups = [
    { title: "Today", quests: quests.filter((quest) => quest.date <= date) },
    { title: "Coming up", quests: quests.filter((quest) => quest.date > date) },
  ];
  const left = groups[0].quests.filter((quest) => !quest.result).length;

  function handleKeys(event) {
    const step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
    if (!step || event.target.tagName !== "BUTTON") return;
    event.preventDefault();
    const rows = [...list.current.querySelectorAll("[data-quest]")].filter((row) => row.querySelector("button"));
    const current = rows.indexOf(event.target.closest("[data-quest]"));
    rows[current + step]?.querySelector("button").focus();
  }

  function setResult(quest, result) {
    nextFocus.current = quest.id;
    change(() => api.setResult(quest.id, result), (after) => resultMessage(game, after, quest, result));
  }

  function undo(quest) {
    nextFocus.current = quest.id;
    change(() => api.undo(quest.id), () => `${quest.name} is open again.`);
  }

  function move(quest, newDate) {
    nextFocus.current = quest.id;
    change(() => api.move(quest.id, newDate), () => `${quest.name} moved to ${formatDate(newDate)}.`);
  }

  async function add(quest) {
    const added = await change(() => api.add(quest), () => `${quest.name} added for ${formatDate(quest.date)}.`);
    if (added) setAdding(false);
  }

  return (
    <main>
      <header>
        <Scene />
        <section className="player" aria-label="Player">
          <h1>Player One</h1>
          <p className="level">Level <b>{player.level}</b></p>
          <p className="coins"><span aria-hidden="true" /> {player.coins} coins</p>
          <div className="bar" role="progressbar" aria-label="Progress to next level" aria-valuemin={0} aria-valuemax={player.level_size} aria-valuenow={player.level_xp}>
            <span style={{ width: `${(100 * player.level_xp) / player.level_size}%` }} />
          </div>
          <p className="xp">{player.xp_to_next} XP to level {player.level + 1}</p>
        </section>
      </header>

      <p className={message.startsWith("Level up") ? "message level-up" : "message"} role="status">
        {message || (quests.length ? "Finish a quest to earn XP and coins." : "Add your first quest to start playing.")}
      </p>

      <div className="columns">
        <section ref={list} onKeyDown={handleKeys}>
          <div className="heading">
            <div>
              <h2>{left ? `${left} ${left === 1 ? "quest" : "quests"} left today` : "Nothing left today"}</h2>
              <p>{formatDate(date)}</p>
            </div>
            <div className="views" role="group" aria-label="Show ratings as">
              {VIEWS.map((option) => (
                <button key={option} aria-pressed={view === option} onClick={() => setView(option)}>{option}</button>
              ))}
            </div>
          </div>

          {adding
            ? <AddQuest choices={choices} today={date} view={view} busy={busy} onAdd={add} onClose={() => setAdding(false)} />
            : <button className="open-add" onClick={() => setAdding(true)}>Add a quest</button>}

          {groups.filter((group) => group.quests.length).map((group) => (
            <section key={group.title}>
              <h2 className="group">{group.title}</h2>
              <ul className="quests">
                {group.quests.map((quest) => (
                  <QuestRow key={`${quest.id} ${quest.date}`} quest={quest} today={date} view={view} busy={busy} onResult={setResult} onUndo={undo} onMove={move} />
                ))}
              </ul>
            </section>
          ))}
          {quests.length > 1 && <p className="hint">↑ ↓ Select · Enter Confirm</p>}
        </section>

        <section className="history">
          <h2>XP history</h2>
          {history.length ? (
            <ol>
              {history.map((entry) => (
                <li key={entry.key}>
                  <span>{entry.reason}</span>
                  <b className={entry.xp < 0 ? "lost" : ""}>{signed(entry.xp)}</b>
                </li>
              ))}
            </ol>
          ) : <p>Every change to your XP will show up here.</p>}
          <p>Total <b>{player.xp} XP</b></p>
        </section>
      </div>
    </main>
  );
}
