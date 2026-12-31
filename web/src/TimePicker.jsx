import { useEffect, useRef, useState } from "react";
import Icon from "./Icon.jsx";

const HOURS = Array.from({ length: 12 }, (_, index) => String(index + 1).padStart(2, "0"));
const MINUTES = Array.from({ length: 12 }, (_, index) => String(index * 5).padStart(2, "0"));
const digits = (text) => text.replace(/\D/g, "").slice(0, 2);

/** The time as the server keeps it, such as "17:30", or "" when no hour is set. */
function toTime({ hour, minute, half }) {
  if (!Number(hour)) return "";
  return `${String((Number(hour) % 12) + (half === "PM" ? 12 : 0)).padStart(2, "0")}:${minute.padStart(2, "0")}`;
}

/** Pick a time from the lists or type it. It starts as "-- : --", which means any time. */
export default function TimePicker({ label, onChange }) {
  const [time, setTime] = useState({ hour: "", minute: "", half: "AM" });
  const [open, setOpen] = useState(false);
  const field = useRef(null), lists = useRef(null);

  useEffect(() => {
    if (!open) return;
    lists.current.scrollIntoView?.({ block: "nearest", behavior: "smooth" });
    const leave = (event) => !field.current.contains(event.target) && setOpen(false);
    document.addEventListener("pointerdown", leave);
    return () => document.removeEventListener("pointerdown", leave);
  }, [open]);

  function change(changes) {
    const next = { ...time, ...changes };
    setTime(next);
    onChange(toTime(next));
  }

  // Tidy what was typed: 17 becomes 5 PM, and an hour alone gets :00.
  function tidy() {
    let { hour, minute, half } = time;
    if (hour !== "") {
      const number = Number(hour);
      if (number > 23) hour = "";
      else {
        if (number > 12) half = "PM";
        if (number === 0) half = "AM";
        hour = String(number % 12 || 12).padStart(2, "0");
      }
    }
    if (minute !== "") minute = Number(minute) > 59 ? "" : minute.padStart(2, "0");
    if (hour && !minute) minute = "00";
    if (hour !== time.hour || minute !== time.minute || half !== time.half) change({ hour, minute, half });
  }

  const list = (name, options, key) => (
    <div role="group" aria-label={name}>
      {options.map((option) => (
        <button type="button" key={option} aria-pressed={time[key] === option}
          onClick={() => change({ [key]: option, ...(key === "hour" && !time.minute && { minute: "00" }) })}>{option}</button>
      ))}
    </div>
  );

  return (
    <div className="time" role="group" aria-label={label} ref={field}
      onKeyDown={(event) => { if (event.key === "Escape") setOpen(false); }}
      onBlur={(event) => { if (!event.currentTarget.contains(event.relatedTarget)) { tidy(); if (event.relatedTarget) setOpen(false); } }}>
      <span className="label">{label}</span>
      <div className="time-box">
        <input inputMode="numeric" autoComplete="off" placeholder="--" aria-label="Hour" value={time.hour} required={Boolean(time.minute)}
          onFocus={(event) => { setOpen(true); event.target.select(); }} onBlur={tidy} onChange={(event) => change({ hour: digits(event.target.value) })} />
        <b>:</b>
        <input inputMode="numeric" autoComplete="off" placeholder="--" aria-label="Minutes" value={time.minute}
          onFocus={(event) => { setOpen(true); event.target.select(); }} onBlur={tidy} onChange={(event) => change({ minute: digits(event.target.value) })} />
        <button type="button" className="half" aria-label={`${time.half}, switch to ${time.half === "AM" ? "PM" : "AM"}`} onClick={() => change({ half: time.half === "AM" ? "PM" : "AM" })}>{time.half}</button>
        <button type="button" className="open" aria-label="Choose a time" aria-expanded={open} onClick={() => setOpen(!open)}><Icon name="down" /></button>
      </div>
      {open && (
        <div className="time-lists" ref={lists}>
          {list("Hours", HOURS, "hour")}
          {list("Minutes list", MINUTES, "minute")}
          {list("AM or PM", ["AM", "PM"], "half")}
          <div className="time-end">
            <button type="button" onClick={() => { change({ hour: "", minute: "" }); setOpen(false); }}>Any time</button>
            <button type="button" className="primary" onClick={() => setOpen(false)}>Set time</button>
          </div>
        </div>
      )}
    </div>
  );
}
