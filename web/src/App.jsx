import { useRef, useState } from "react";
import Scene from "./Scene.jsx";
import { createSampleApi } from "./sampleApi.js";

const VIEWS = ["Stars", "Ranks", "Both"];

function formatTime(time) {
  if (!time) return "Any time";
  const [hours, minutes] = time.split(":").map(Number);
  return `${hours % 12 || 12}:${String(minutes).padStart(2, "0")} ${hours < 12 ? "AM" : "PM"}`;
}

function formatDate(date) {
  return new Date(`${date}T12:00:00`).toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" });
}

const signed = (number) => (number < 0 ? `−${-number}` : `+${number}`);

function Rating({ quest, view }) {
  return (
    <span className="rating">
      {view !== "Stars" && <b className={`rank rank-${quest.rank}`} aria-label={`Rank ${quest.rank}`}>{quest.rank}</b>}
      {view !== "Ranks" && (
        <span role="img" aria-label={`${quest.rating} out of 5 stars`}>
          {"★".repeat(quest.rating)}<i>{"★".repeat(5 - quest.rating)}</i>
        </span>
      )}
    </span>
  );
}

function QuestRow({ quest, today, view, onResult }) {
  const late = quest.date < today;
  return (
    <li className={quest.result ? "settled" : ""}>
      <div className="what">
        <h3>{quest.name}</h3>
        <p>{late ? "Yesterday, last chance today" : formatTime(quest.start_time)}</p>
      </div>
      <Rating quest={quest} view={view} />
      <p className="worth">
        <b>+{quest.xp_gained} XP</b>
        <span>+{quest.coins} coins</span>
        <span>−{quest.xp_lost} XP if missed</span>
      </p>
      {quest.result ? (
        <p className="result">{quest.result === "done" ? "Done" : "Excused"}</p>
      ) : (
        <div className="actions">
          <button className="done" onClick={() => onResult(quest, "done")} aria-label={`Finish ${quest.name}`}>Done</button>
          <button className="excuse" onClick={() => onResult(quest, "excused")} aria-label={`Excuse ${quest.name}`}>Excuse</button>
        </div>
      )}
    </li>
  );
}

export default function App() {
  const api = useRef(null);
  api.current ??= createSampleApi();
  const [state, setState] = useState(() => api.current.today());
  const [view, setView] = useState("Both");
  const [message, setMessage] = useState("");
  const list = useRef(null);
  const { player, quests, history } = state;
  const levelSize = player.next_level_xp - player.level_start_xp;
  const levelXp = player.xp - player.level_start_xp;
  const left = quests.filter((quest) => !quest.result).length;

  function focusQuest(step) {
    const buttons = [...list.current.querySelectorAll(".done")];
    const row = document.activeElement.closest("li");
    const current = buttons.findIndex((button) => button.closest("li") === row);
    buttons[Math.min(Math.max(current + step, 0), buttons.length - 1)]?.focus();
  }

  function handleKeys(event) {
    if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
    event.preventDefault();
    focusQuest(event.key === "ArrowDown" ? 1 : -1);
  }

  function handleResult(quest, result) {
    focusQuest(list.current.querySelector("li:last-child")?.contains(document.activeElement) ? -1 : 1);
    const next = api.current.setResult(quest.id, result);
    setState(next);
    if (next.player.level > player.level) setMessage(`Level up! You reached level ${next.player.level}.`);
    else if (result === "done") setMessage(`${quest.name} done: +${quest.xp_gained} XP and ${quest.coins} coins.`);
    else setMessage(`${quest.name} excused. You didn't lose any XP.`);
  }

  function restart() {
    api.current = createSampleApi();
    setState(api.current.today());
    setMessage("");
  }

  return (
    <main>
      <header>
        <Scene />
        <section className="player" aria-label="Player">
          <h1>{player.name}</h1>
          <p className="level">Level <b>{player.level}</b></p>
          <p className="coins"><span aria-hidden="true" /> {player.coins} coins</p>
          <div className="bar" role="progressbar" aria-label="Progress to next level" aria-valuemin={0} aria-valuemax={levelSize} aria-valuenow={levelXp}>
            <span style={{ width: `${(100 * levelXp) / levelSize}%` }} />
          </div>
          <p className="xp">{levelXp} of {levelSize} XP to level {player.level + 1}</p>
        </section>
      </header>

      <p className={message.startsWith("Level up") ? "message level-up" : "message"} role="status">
        {message || "Sample quests. Finish all five to level up."}
      </p>

      <div className="columns">
        <section>
          <div className="heading">
            <div>
              <h2>{left ? `${left} ${left === 1 ? "quest" : "quests"} left` : "All quests settled"}</h2>
              <p>{formatDate(state.date)}</p>
            </div>
            <div className="views" role="group" aria-label="Show ratings as">
              {VIEWS.map((option) => (
                <button key={option} aria-pressed={view === option} onClick={() => setView(option)}>{option}</button>
              ))}
            </div>
          </div>
          <ul className="quests" ref={list} onKeyDown={handleKeys}>
            {quests.map((quest) => <QuestRow key={quest.id} quest={quest} today={state.date} view={view} onResult={handleResult} />)}
          </ul>
          <p className="hint">↑ ↓ Select · Enter Confirm</p>
        </section>

        <section className="history">
          <h2>XP history</h2>
          <ol>
            {[...history].reverse().slice(0, 7).map((entry) => (
              <li key={entry.key}>
                <span>{entry.reason}</span>
                <b className={entry.xp < 0 ? "lost" : ""}>{signed(entry.xp)}</b>
              </li>
            ))}
          </ol>
          <p>Total <b>{player.xp} XP</b></p>
          <button onClick={restart}>Restart the sample day</button>
        </section>
      </div>
    </main>
  );
}
