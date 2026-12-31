import { useState } from "react";
import Rating from "./Rating.jsx";
import { addDays, formatDate, formatTime } from "./format.js";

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
    <form className="move" onSubmit={(event) => { event.preventDefault(); onMove(quest, date); }}>
      <label>
        Move to
        <input type="date" value={date} min={today} required autoFocus onChange={(event) => setDate(event.target.value)} />
      </label>
      <button className="done" disabled={busy}>Move quest</button>
      <button type="button" onClick={onClose}>Keep date</button>
    </form>
  );
}

export default function QuestRow({ quest, today, view, busy, onResult, onUndo, onMove }) {
  const [moving, setMoving] = useState(false);
  return (
    <li className={quest.result ? "settled" : ""} data-quest={quest.id}>
      <div className="what">
        <h3>{quest.name}</h3>
        <p>{when(quest, today)}</p>
      </div>
      <Rating rating={quest.rating} rank={quest.rank} view={view} />
      <p className="worth">
        <b>+{quest.xp_gained} XP</b>
        <span>+{quest.coins} coins</span>
        <span>−{quest.xp_lost} XP if missed</span>
      </p>
      {quest.result ? (
        <div className="actions">
          <p className="result">{RESULTS[quest.result]}</p>
          {quest.can_undo && <button disabled={busy} onClick={() => onUndo(quest)} aria-label={`Undo ${quest.name}`}>Undo</button>}
        </div>
      ) : moving ? (
        <MoveForm quest={quest} today={today} busy={busy} onMove={onMove} onClose={() => setMoving(false)} />
      ) : (
        <div className="actions">
          <button className="done" disabled={busy} onClick={() => onResult(quest, "done")} aria-label={`Finish ${quest.name}`}>Done</button>
          <button disabled={busy} onClick={() => setMoving(true)} aria-label={`Move ${quest.name}`}>Move</button>
          <button disabled={busy} onClick={() => onResult(quest, "cancelled")} aria-label={`Cancel ${quest.name}`}>Cancel</button>
        </div>
      )}
    </li>
  );
}
