import { useEffect, useRef, useState } from "react";
import Hero from "./Hero.jsx";
import Icon, { Coin } from "./Icon.jsx";
import QuestLog from "./QuestLog.jsx";
import Shop from "./Shop.jsx";
import { api as realApi } from "./api.js";
import { formatDate, formatDays, plural, signed } from "./format.js";

const PAGES = [["home", "Home"], ["shop", "Shop"]];

function resultMessage(before, after, quest, result) {
  if (after.player.level > before.player.level) return `Level up! You reached level ${after.player.level}.`;
  if (result === "done") return `${quest.name} done: +${quest.xp_gained} XP and ${plural(quest.coins, "coin")}.`;
  return `${quest.name} cancelled. You didn't lose any XP.`;
}

function missedMessage(missed) {
  const xp = missed.reduce((total, entry) => total + entry.xp, 0);
  return `You missed ${missed.length === 1 ? "a quest" : `${missed.length} quests`}: ${xp ? `${signed(xp)} XP` : "no XP lost"}.`;
}

function History({ entries }) {
  return (
    <section className="history">
      <h2>Recent activity</h2>
      {entries.length ? (
        <ol>
          {entries.slice(0, 12).map((entry) => (
            <li key={entry.key}>
              <span>{entry.reason}</span>
              {entry.xp ? <b className={entry.xp < 0 ? "lost" : "won"}>{signed(entry.xp)} XP</b>
                : entry.coins ? <b className="spent">{signed(entry.coins)} coins</b> : null}
            </li>
          ))}
        </ol>
      ) : <p>Every change to your XP and coins will show up here.</p>}
    </section>
  );
}

export default function App({ api = realApi }) {
  const [game, setGame] = useState(null);
  const [choices, setChoices] = useState(null);
  const [page, setPage] = useState("home");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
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

  // Messages leave after a while, so they don't cover the page.
  useEffect(() => {
    if (!message || !game) return;
    const timer = setTimeout(() => setMessage(""), 7000);
    return () => clearTimeout(timer);
  }, [message, game]);

  // Buttons are off while saving, so put the keyboard back once they return.
  useEffect(() => {
    if (busy || !nextFocus.current) return;
    const card = document.querySelector(`[data-quest="${nextFocus.current}"]`);
    const closed = card?.closest("details:not([open])");
    (closed ? closed.querySelector("summary") : card?.querySelector("button:enabled"))?.focus();
    nextFocus.current = null;
  }, [busy]);

  if (!game || !choices) {
    return <main className="loading"><p role="status">{message || "Loading your quests"}</p></main>;
  }

  function openPage(id) {
    setPage(id);
    window.scrollTo(0, 0);
  }

  const { player } = game;
  const today = game.quests.filter((quest) => quest.date === game.date && quest.result !== "cancelled");

  function onQuest(quest, request, describe) {
    nextFocus.current = quest.id;
    return change(request, describe);
  }

  const questActions = {
    onAdd: (quest) => change(() => api.add(quest), () => (quest.repeat_days.length
      ? `${quest.name} added. Repeats: ${formatDays(quest.repeat_days)}.`
      : `${quest.name} added for ${formatDate(quest.date)}.`)),
    onResult: (quest, result) => onQuest(quest, () => api.setResult(quest.id, result), (after) => resultMessage(game, after, quest, result)),
    onUndo: (quest) => onQuest(quest, () => api.undo(quest.id), () => `${quest.name} is open again.`),
    onMove: (quest, date) => onQuest(quest, () => api.move(quest.id, date), () => `${quest.name} moved to ${formatDate(date)}.`),
    onStop: (quest) => onQuest(quest, () => api.stopRepeating(quest.plan_id), () => `${quest.name} won't repeat any more.`),
  };

  return (
    <div className="app">
      <nav aria-label="Pages">
        <p className="logo"><span>Life</span><b>XP</b></p>
        {PAGES.map(([id, name]) => (
          <button key={id} title={name} aria-current={page === id ? "page" : undefined} onClick={() => openPage(id)}><Icon name={id} /><span>{name}</span></button>
        ))}
        <button disabled title="Friends, coming in a later phase"><Icon name="friends" /><span>Friends</span></button>
      </nav>

      <main>
        <header>
          <h1>{page === "home" ? "Home" : "Shop"}</h1>
          <p className="wallet"><Coin /> {player.coins}<span className="sr"> coins</span></p>
        </header>
        {/* Phones stack these. Computers put the player on the left, beside either page. */}
        <div className={`columns on-${page}`}>
          <Hero player={player} busy={busy} done={today.filter((quest) => quest.result === "done").length} total={today.length}
            onChoose={(id, name) => change(() => api.use(id), () => `${name} character chosen.`)} />
          <div>
            {page === "home" ? (
              <>
                <QuestLog game={game} choices={choices} busy={busy} {...questActions} />
                <History entries={game.history} />
              </>
            ) : (
              <Shop game={game} busy={busy}
                onBuy={(item) => change(() => api.buy(item.id), () => `${item.name} is yours, and it's in use.`)}
                onUse={(item) => change(() => api.use(item.id), () => `Now using: ${item.name}.`)} />
            )}
          </div>
        </div>
      </main>

      <p className={`toast ${message ? "shown" : ""} ${message.startsWith("Level up") ? "level-up" : ""}`} role="status">{message}</p>
    </div>
  );
}
