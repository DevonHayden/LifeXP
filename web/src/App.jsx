import { useEffect, useRef, useState } from "react";
import Badges from "./Badges.jsx";
import Hero from "./Hero.jsx";
import Icon, { Coin } from "./Icon.jsx";
import Intro from "./Intro.jsx";
import QuestLog from "./QuestLog.jsx";
import Shop from "./Shop.jsx";
import SignIn from "./SignIn.jsx";
import Tour from "./Tour.jsx";
import { api as realApi } from "./api.js";
import { formatDate, formatDays, plural, signed } from "./format.js";

const PAGES = [["home", "Home"], ["shop", "Shop"], ["badges", "Badges"]];

function resultMessage(before, after, quest, result) {
  if (after.player.level > before.player.level) return `Level up. You are now level ${after.player.level}.`;
  if (result === "done") return `${quest.name} complete. +${quest.xp_gained} XP. +${plural(quest.coins, "coin")}.`;
  return `${quest.name} cancelled. No XP lost.`;
}

function missedMessage(missed) {
  const xp = missed.reduce((total, entry) => total + entry.xp, 0);
  return `${plural(missed.length, "quest")} missed. ${xp ? `${signed(xp)} XP. Noted` : "No XP left to take"}.`;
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
      ) : <p>No activity yet. I am waiting.</p>}
    </section>
  );
}

export default function App({ api = realApi }) {
  const [game, setGame] = useState(null);
  const [choices, setChoices] = useState(null);
  const [page, setPage] = useState("home");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [intro, setIntro] = useState(null); // null, "screens" or "tour"
  const [signedOut, setSignedOut] = useState(false);
  const nextFocus = useRef(null);

  // Send one change, show the updated game, then say what happened.
  async function change(request, describe) {
    setBusy(true);
    try {
      const after = await request();
      const had = new Set(game.badges.filter((badge) => badge.earned).map((badge) => badge.id));
      const badges = after.badges.filter((badge) => badge.earned && !had.has(badge.id)).map((badge) => badge.name);
      setGame(after);
      setMessage([describe(after), badges.length && `Badge earned: ${badges.join(", ")}.`].filter(Boolean).join(" "));
      return true;
    } catch (problem) {
      if (problem.signedOut) leave();
      else setMessage(problem.message);
      return false;
    } finally {
      setBusy(false);
    }
  }

  function leave() {
    setSignedOut(true);
    setGame(null);
    setIntro(null);
    setPage("home");
    setMessage("");
  }

  async function open(justCreated = false) {
    try {
      const [options, opened] = await Promise.all([api.choices(), api.open()]);
      setChoices(options);
      setGame(opened);
      setSignedOut(false);
      // A new player gets the introduction. One who left partway goes back to the tour.
      const { intro_done, username } = opened.player;
      if (!intro_done) setIntro((current) => current ?? (username && !justCreated ? "tour" : "screens"));
      if (opened.just_missed.length) setMessage(missedMessage(opened.just_missed));
    } catch (problem) {
      if (problem.signedOut) leave();
      else setMessage(problem.message);
    }
  }

  useEffect(() => {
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

  if (signedOut) return <SignIn api={api} onSignedIn={open} />;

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
    onAdd: (quest) => change(() => api.add(quest), () => {
      if (intro) return ""; // the tour says it instead
      return quest.repeat_days.length
        ? `${quest.name} logged. Repeats: ${formatDays(quest.repeat_days)}.`
        : `${quest.name} logged for ${formatDate(quest.date)}.`;
    }),
    onAddMany: (quests) => change(() => api.addMany(quests), () => (intro ? "" : `${plural(quests.length, "quest")} logged. Begin.`)),
    onTitles: (quest, titles) => change(() => api.setTitles(quest.id, titles), () => "Titles recorded."),
    onResult: (quest, result) => onQuest(quest, () => api.setResult(quest.id, result), (after) => resultMessage(game, after, quest, result)),
    onUndo: (quest) => onQuest(quest, () => api.undo(quest.id), () => `${quest.name} reopened.`),
    onMove: (quest, date) => onQuest(quest, () => api.move(quest.id, date), () => `${quest.name} moved to ${formatDate(date)}.`),
    onStop: (quest) => onQuest(quest, () => api.stopRepeating(quest.plan_id), () => `${quest.name} will not repeat.`),
  };

  const replay = player.intro_done;

  function startTour() {
    openPage("home");
    setIntro("tour");
  }

  async function finishIntro() {
    if (!replay) await change(api.finishIntro, () => "");
    openPage("home");
    setIntro(null);
  }

  if (intro === "screens") {
    return (
      <Intro player={player} message={message} busy={busy} nameIsSet={!replay && player.username} onDone={startTour} onLeave={replay ? () => setIntro(null) : null}
        onUsername={(username) => change(() => api.setUsername(username), () => "")} />
    );
  }

  return (
    <div className="app">
      <nav aria-label="Pages">
        <p className="logo"><span>Life</span><b>XP</b></p>
        {PAGES.map(([id, name]) => (
          <button key={id} title={name} data-tour={`nav-${id}`} aria-current={page === id ? "page" : undefined} onClick={() => openPage(id)}><Icon name={id} /><span>{name}</span></button>
        ))}
        <button disabled title="Friends, coming in a later phase"><Icon name="friends" /><span>Friends</span></button>
        <button title="Guide: replay the introduction" onClick={() => setIntro("screens")}><Icon name="guide" /><span>Guide</span></button>
      </nav>

      <main>
        <header>
          <h1>{PAGES.find(([id]) => id === page)[1]}</h1>
          <p className="wallet"><Coin /> {player.coins}<span className="sr"> coins</span></p>
        </header>
        {/* Phones stack these. Computers put the player on the left, beside either page. */}
        <div className={`columns on-${page}`}>
          <Hero player={player} doubleUntil={game.payday.active_until} done={today.filter((quest) => quest.result === "done").length} total={today.length}
            onChangeBackground={() => { openPage("shop"); setTimeout(() => document.getElementById("backgrounds")?.scrollIntoView({ block: "start" })); }} />
          <div>
            {page === "home" ? (
              <>
                <QuestLog game={game} choices={choices} busy={busy} {...questActions} />
                <History entries={game.history} />
                {api.signOut && (
                  <p className="account">Signed in as {player.username}. <button disabled={busy} onClick={async () => { try { await api.signOut(); leave(); } catch (problem) { setMessage(problem.message); } }}>Sign out</button></p>
                )}
              </>
            ) : page === "badges" ? (
              <Badges game={game} busy={busy} onUsePayday={() => change(api.usePayday, () => "Payday! active. 2X XP for 24 hours.")} />
            ) : (
              <Shop game={game} busy={busy}
                onBuy={(item) => change(() => api.buy(item.id), () => `${item.name} acquired. In use now.`)}
                onUse={(item) => change(() => api.use(item.id), () => `${item.name} in use.`)} />
            )}
          </div>
        </div>
      </main>

      {intro === "tour" && <Tour username={player.username} quests={game.quests} page={page} onFinish={finishIntro} replay={replay} />}
      <p className={`toast ${message ? "shown" : ""} ${message.startsWith("Level up") ? "level-up" : ""}`} role="status">{message}</p>
    </div>
  );
}
