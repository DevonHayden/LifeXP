import { useState } from "react";
import Icon, { Flame, Token } from "./Icon.jsx";
import Rating from "./Rating.jsx";
import { addDays, formatDate, formatDays, formatTime, plural } from "./format.js";

const RESULTS = { done: "Done", cancelled: "Cancelled", missed: "Missed" };

function when(quest, today) {
  if (quest.date < today) return quest.result ? "Yesterday" : "Yesterday, last chance today";
  if (quest.date === today) return formatTime(quest.start_time);
  const day = formatDate(quest.date, "short");
  return quest.start_time ? `${day}, ${formatTime(quest.start_time)}` : day;
}

function MoveForm({ quest, today, busy, onMove, onClose }) {
  // Suggest today for a late quest, and the next day for any other.
  const [date, setDate] = useState(quest.date < today ? today : addDays(quest.date, 1));
  return (
    <form className="options" onSubmit={(event) => { event.preventDefault(); onMove(quest, date); }}>
      <label>
        Move to
        <input type="date" value={date} min={today} required autoFocus onChange={(event) => setDate(event.target.value)} />
      </label>
      <button className="primary" disabled={busy}>Move quest</button>
      <button type="button" onClick={onClose}>Keep date</button>
    </form>
  );
}

/** Blanks to fill in, such as three series to find. They can be saved a few at a time. */
function Titles({ quest, busy, onTitles }) {
  const [titles, setTitles] = useState(quest.titles);
  const changed = titles.join("\n") !== quest.titles.join("\n");
  return (
    <form className="titles" onSubmit={(event) => { event.preventDefault(); onTitles(quest, titles); }}>
      {titles.map((title, index) => (
        <input key={index} value={title} maxLength={80} placeholder={`Title ${index + 1}`} aria-label={`Title ${index + 1} for ${quest.name}`}
          onChange={(event) => setTitles(titles.with(index, event.target.value))} />
      ))}
      {changed && <button disabled={busy}>Save titles</button>}
    </form>
  );
}

export default function QuestCard({ quest, today, view, busy, doubled, onTitles, onResult, onUndo, onMove, onStop }) {
  const [open, setOpen] = useState(null); // null, "options", "move" or "stop"
  const { name } = quest;
  const toggle = () => setOpen(open ? null : "options");

  return (
    <li className={`quest ${quest.result ? `settled ${quest.result}` : ""}`} data-quest={quest.id}>
      <Rating rating={quest.rating} rank={quest.rank} view={view} />
      <div className="what">
        <h4>{name}</h4>
        <p>{when(quest, today)}{quest.plan_id && ` · ${formatDays(quest.days)}`}</p>
      </div>
      {quest.plan_id && (
        <p className={quest.streak ? "streak" : "streak cold"} title={`${plural(quest.streak, "time")} in a row`}>
          <Flame /><span className="sr">Streak: </span>{quest.streak}
        </p>
      )}
      <p className="tags">
        <span className="gain">+{quest.xp_gained} XP{doubled && !quest.result && <Token size={20} />}</span>
        <span className="loss">−{quest.xp_lost} XP if missed</span>
        <span className="coins">+{plural(quest.coins, "coin")}</span>
      </p>

      {quest.titles?.length > 0 && <Titles key={quest.titles.join("\n")} quest={quest} busy={busy} onTitles={onTitles} />}

      {quest.result ? (
        <div className="actions">
          <p className="result">{RESULTS[quest.result]}</p>
          {quest.can_undo && <button disabled={busy} onClick={() => onUndo(quest)} aria-label={`Undo ${name}`}>Undo</button>}
        </div>
      ) : (
        <div className="actions">
          <button className="primary" disabled={busy} onClick={() => onResult(quest, "done")} aria-label={`Finish ${name}`}>Done</button>
          <button className="share" disabled aria-label={`Share ${name} with friends, coming later`} title="Coming with the friends update"><Icon name="friends" />Share with friends</button>
          <button className="round" aria-expanded={Boolean(open)} onClick={toggle} aria-label={`More for ${name}`}><Icon name="more" /></button>
        </div>
      )}

      {!quest.result && open === "options" && (
        <div className="options">
          <button disabled={busy} onClick={() => setOpen("move")}>Move</button>
          <button disabled={busy} onClick={() => onResult(quest, "cancelled")}>{quest.plan_id ? "Cancel this one" : "Cancel quest"}</button>
          {quest.plan_id && <button disabled={busy} onClick={() => setOpen("stop")}>Stop repeating</button>}
        </div>
      )}
      {!quest.result && open === "move" && <MoveForm quest={quest} today={today} busy={busy} onMove={onMove} onClose={() => setOpen(null)} />}
      {!quest.result && open === "stop" && (
        <div className="options">
          <p>Remove every {name} quest after today? Its streak ends too.</p>
          <button className="danger" disabled={busy} onClick={() => onStop(quest)}>Stop repeating</button>
          <button onClick={() => setOpen(null)}>Keep it</button>
        </div>
      )}
    </li>
  );
}
