import { useState } from "react";
import Rating from "./Rating.jsx";
import { DAYS } from "./format.js";

export default function AddQuest({ choices, today, view, busy, onAdd, onClose }) {
  const [name, setName] = useState("");
  const [rating, setRating] = useState(2);
  const [date, setDate] = useState(today);
  const [time, setTime] = useState("");
  const [repeats, setRepeats] = useState(false);
  const [days, setDays] = useState([]);
  const categories = [...new Set(choices.activities.map((activity) => activity.category))];
  const worth = choices.ratings.find((option) => option.rating === rating);

  function pick(event) {
    const activity = choices.activities.find((option) => option.name === event.target.value);
    setName(activity?.name ?? "");
    if (activity) setRating(activity.rating);
  }

  function toggleDay(day) {
    setDays(days.includes(day) ? days.filter((other) => other !== day) : [...days, day]);
  }

  function submit(event) {
    event.preventDefault();
    onAdd({ name, rating, date, start_time: time || null, repeat_days: repeats ? days : [] });
  }

  return (
    <form className="add" data-tour="form" onSubmit={submit} aria-label="Add a quest">
      <label>
        Common activities
        <select autoFocus onChange={pick} defaultValue="">
          <option value="">Write my own</option>
          {categories.map((category) => (
            <optgroup key={category} label={category}>
              {choices.activities.filter((activity) => activity.category === category).map((activity) => (
                <option key={activity.name}>{activity.name}</option>
              ))}
            </optgroup>
          ))}
        </select>
      </label>
      <label>
        Quest name
        <input value={name} maxLength={60} required onChange={(event) => setName(event.target.value)} />
      </label>
      <fieldset className="wide">
        <legend>How often?</legend>
        <label className="chip"><input type="radio" name="often" checked={!repeats} onChange={() => setRepeats(false)} />One time</label>
        <label className="chip"><input type="radio" name="often" checked={repeats} onChange={() => setRepeats(true)} />Repeats</label>
      </fieldset>
      {repeats && (
        <fieldset className="wide">
          <legend>On which days?</legend>
          {DAYS.map(([id, label]) => (
            <label className="chip" key={id}><input type="checkbox" checked={days.includes(id)} onChange={() => toggleDay(id)} />{label}</label>
          ))}
        </fieldset>
      )}
      <label>
        {repeats ? "Starting" : "Date"}
        <input type="date" value={date} min={today} required onChange={(event) => setDate(event.target.value)} />
      </label>
      <label>
        Time, if it has one
        <input type="time" value={time} onChange={(event) => setTime(event.target.value)} />
      </label>
      <fieldset className="wide">
        <legend>How big is it?</legend>
        {choices.ratings.map((option) => (
          <label className="chip" key={option.rating}>
            <input type="radio" name="rating" checked={option.rating === rating} onChange={() => setRating(option.rating)} />
            <Rating rating={option.rating} rank={option.rank} view={view} />
          </label>
        ))}
      </fieldset>
      <p className="tags wide">
        <span className="gain">+{worth.xp_gained} XP</span>
        <span className="loss">−{worth.xp_lost} XP if missed</span>
        <span className="coins">+{worth.coins} coins</span>
      </p>
      <div className="wide form-end">
        <button className="primary" disabled={busy || (repeats && !days.length)}>Add quest</button>
        <button type="button" onClick={onClose}>Close</button>
      </div>
    </form>
  );
}
