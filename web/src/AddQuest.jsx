import { useState } from "react";
import Rating from "./Rating.jsx";

export default function AddQuest({ choices, today, view, busy, onAdd, onClose }) {
  const [name, setName] = useState("");
  const [rating, setRating] = useState(2);
  const [date, setDate] = useState(today);
  const [time, setTime] = useState("");
  const categories = [...new Set(choices.activities.map((activity) => activity.category))];
  const worth = choices.ratings.find((option) => option.rating === rating);

  function pick(event) {
    const activity = choices.activities.find((option) => option.name === event.target.value);
    setName(activity?.name ?? "");
    if (activity) setRating(activity.rating);
  }

  function submit(event) {
    event.preventDefault();
    onAdd({ name, rating, date, start_time: time || null });
  }

  return (
    <form className="add" onSubmit={submit} aria-label="Add a quest">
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
      <label>
        Date
        <input type="date" value={date} min={today} required onChange={(event) => setDate(event.target.value)} />
      </label>
      <label>
        Time, if it has one
        <input type="time" value={time} onChange={(event) => setTime(event.target.value)} />
      </label>
      <fieldset>
        <legend>How big is it?</legend>
        {choices.ratings.map((option) => (
          <label key={option.rating}>
            <input type="radio" name="rating" checked={option.rating === rating} onChange={() => setRating(option.rating)} />
            <Rating rating={option.rating} rank={option.rank} view={view} />
          </label>
        ))}
      </fieldset>
      <p className="worth">
        <b>+{worth.xp_gained} XP</b> <span>+{worth.coins} coins</span> <span>−{worth.xp_lost} XP if missed</span>
      </p>
      <div className="actions">
        <button className="done" disabled={busy}>Add quest</button>
        <button type="button" onClick={onClose}>Close</button>
      </div>
    </form>
  );
}
