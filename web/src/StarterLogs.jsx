import { useEffect, useRef, useState } from "react";
import { DAYS, formatDays, plural } from "./format.js";

const isOpen = (quests, name) => quests.some((quest) => !quest.result && quest.name.toLowerCase() === name.toLowerCase());

function worth({ rating, rank, xp_gained, xp_lost }, view) {
  return `${view === "Stars" ? plural(rating, "star") : rank}: +${xp_gained} XP, −${xp_lost} if missed`;
}

/** One suggested quest, with everything about it open to change. */
function Row({ row, ratings, view, onChange }) {
  const toggleDay = (day) => onChange({ days: row.days.includes(day) ? row.days.filter((other) => other !== day) : [...row.days, day] });
  const ordered = DAYS.map(([id]) => id).filter((id) => row.days.includes(id));
  return (
    <li className={row.picked ? "row" : "row skipped"}>
      <label className="include">
        <input type="checkbox" checked={row.picked} onChange={() => onChange({ picked: !row.picked })} />
        <span className="sr">Include {row.original}</span>
      </label>
      <input value={row.name} maxLength={60} aria-label={`Name for ${row.original}`} disabled={!row.picked} onChange={(event) => onChange({ name: event.target.value })} />
      {!row.picked && row.logged && <p className="hint">Already in your log.</p>}
      {row.picked && (
        <>
          <select value={row.rating} aria-label={`Rank of ${row.original}`} onChange={(event) => onChange({ rating: Number(event.target.value) })}>
            {ratings.map((option) => <option key={option.rating} value={option.rating}>{worth(option, view)}</option>)}
          </select>
          {row.titles ? <p className="hint">One time. You'll fill in {row.titles} titles on the quest.</p> : (
            <fieldset>
              <legend>{row.days.length ? `Repeats: ${formatDays(ordered)}` : row.ask_days ? "Choose your days" : "One time"}</legend>
              {DAYS.map(([id, label]) => (
                <label className="chip day" key={id}><input type="checkbox" checked={row.days.includes(id)} onChange={() => toggleDay(id)} />{label}</label>
              ))}
            </fieldset>
          )}
        </>
      )}
    </li>
  );
}

function EditLog({ log, choices, quests, today, view, busy, onAdd, onBack }) {
  const [start, setStart] = useState(today);
  const [rows, setRows] = useState(() => log.quests.map((quest) => {
    const logged = isOpen(quests, quest.name);
    return { ...quest, original: quest.name, logged, picked: !logged };
  }));
  const heading = useRef(null);
  useEffect(() => { heading.current.focus({ preventScroll: true }); heading.current.scrollIntoView?.({ block: "start" }); }, []);
  const picked = rows.filter((row) => row.picked);
  const needsDays = picked.filter((row) => row.ask_days && !row.days.length);
  const ready = picked.length > 0 && !needsDays.length && picked.every((row) => row.name.trim());

  function submit(event) {
    event.preventDefault();
    onAdd(picked.map(({ name, rating, days, titles }) => ({ name, rating, date: start, start_time: null, repeat_days: days, titles })));
  }

  return (
    <form className="edit-log" onSubmit={submit} aria-label={log.name}>
      <div>
        <h3 ref={heading} tabIndex={-1}>{log.name}</h3>
        <p className="hint">Untick what doesn't fit, and change the rest.</p>
      </div>
      <ul>
        {rows.map((row, index) => (
          <Row key={row.original} row={row} ratings={choices.ratings} view={view} onChange={(changes) => setRows(rows.with(index, { ...row, ...changes }))} />
        ))}
      </ul>
      <label>
        Starting
        <input type="date" value={start} min={today} required onChange={(event) => setStart(event.target.value)} />
      </label>
      {needsDays.length > 0 && <p className="hint needs">Choose days for: {needsDays.map((row) => row.name || row.original).join(", ")}.</p>}
      <div className="form-end">
        <button className="primary" disabled={busy || !ready}>{picked.length ? `Add ${plural(picked.length, "quest")}` : "Add quests"}</button>
        <button type="button" onClick={onBack}>Other logs</button>
      </div>
    </form>
  );
}

export default function StarterLogs({ choices, onClose, ...rest }) {
  const [log, setLog] = useState(null);
  if (log) return <EditLog log={log} choices={choices} onBack={() => setLog(null)} {...rest} />;
  return (
    <div className="edit-log">
      <p className="hint">Pick the one that sounds like you. You can change anything before you add it.</p>
      <ul className="logs">
        {choices.starter_logs.map((option) => (
          <li key={option.name}>
            <button onClick={() => setLog(option)}>
              <b>{option.name}</b>
              <span>{option.about}</span>
              <small>{option.quests.map((quest) => quest.name).join(", ")}</small>
            </button>
          </li>
        ))}
      </ul>
      <div className="form-end"><button onClick={onClose}>Close</button></div>
    </div>
  );
}
