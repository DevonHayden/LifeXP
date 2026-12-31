export function formatTime(time) {
  if (!time) return "Any time";
  const [hours, minutes] = time.split(":").map(Number);
  return `${hours % 12 || 12}:${String(minutes).padStart(2, "0")} ${hours < 12 ? "AM" : "PM"}`;
}

// Noon keeps the date the same in every time zone.
const atNoon = (date) => new Date(`${date}T12:00:00Z`);

export function addDays(date, days) {
  const result = atNoon(date);
  result.setUTCDate(result.getUTCDate() + days);
  return result.toISOString().slice(0, 10);
}

export function formatDate(date, length = "long") {
  return atNoon(date).toLocaleDateString("en-US", { weekday: length, month: length, day: "numeric", timeZone: "UTC" });
}

export const signed = (number) => (number < 0 ? `−${-number}` : `+${number}`);

export const DAYS = [["mon", "Mon"], ["tue", "Tue"], ["wed", "Wed"], ["thu", "Thu"], ["fri", "Fri"], ["sat", "Sat"], ["sun", "Sun"]];

export function formatDays(days) {
  if (days.length === 7) return "Every day";
  if (days.join() === "mon,tue,wed,thu,fri") return "Weekdays";
  return DAYS.filter(([id]) => days.includes(id)).map(([, name]) => name).join(", ");
}

export const plural = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;
