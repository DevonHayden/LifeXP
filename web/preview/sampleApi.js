// Stands in for the Python server in the preview page, with sample quests that
// only live in the open tab. It copies the main rules and skips the rest: the real
// ones are in the rules folder.
import { addDays } from "../src/format.js";
import { check } from "./content.js";

const WEEK = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"];
const RATINGS = [["E", 10, 5], ["D", 20, 10], ["C", 30, 15], ["B", 40, 20], ["A", 60, 30]]
  .map(([rank, xp, half], index) => ({ rating: index + 1, rank, xp_gained: xp, xp_lost: half, coins: half }));
const ACTIVITIES = [
  ["Do laundry", "Home", 1], ["Clean your room", "Home", 2], ["Go to the gym", "Health", 2], ["Get 8 hours of sleep", "Health", 2],
  ["Hang out with friends", "Social", 2], ["Go to class", "School", 3], ["Study for an hour", "School", 3], ["Take an exam", "School", 5],
  ["Work a shift", "Work", 4], ["Apply for a job", "Work", 3],
].map(([name, category, rating]) => ({ name, category, rating }));
// Copied from rules/src/rules/starter_logs.py.
const STARTER_LOGS = [
  {"name": "Book Worm", "about": "One more chapter. Then one more after that.", "quests": [{"name": "Read for 1 hour", "rating": 2, "days": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"], "ask_days": false, "titles": 0}, {"name": "Study for 1 hour", "rating": 3, "days": ["mon", "tue", "wed", "thu", "fri"], "ask_days": false, "titles": 0}, {"name": "Find 3 new series to read", "rating": 1, "days": [], "ask_days": false, "titles": 3}]},
  {"name": "Scholar", "about": "Future you is already saying thanks.", "quests": [{"name": "Go to class", "rating": 3, "days": [], "ask_days": true, "titles": 0}, {"name": "Study for 2 hours", "rating": 4, "days": ["mon", "wed", "sat"], "ask_days": false, "titles": 0}, {"name": "Make a study guide", "rating": 3, "days": [], "ask_days": false, "titles": 0}]},
  {"name": "Workaholic", "about": "Clock in. Stack up. Cash out.", "quests": [{"name": "Go to work", "rating": 4, "days": [], "ask_days": true, "titles": 0}, {"name": "Pick up overtime", "rating": 4, "days": [], "ask_days": false, "titles": 0}, {"name": "Put money into savings", "rating": 2, "days": [], "ask_days": false, "titles": 0}]},
  {"name": "Athlete", "about": "Show up today. Be stronger next week.", "quests": [{"name": "Go to the gym", "rating": 2, "days": ["mon", "wed", "fri"], "ask_days": false, "titles": 0}, {"name": "Go for a walk", "rating": 1, "days": ["tue", "thu", "sat"], "ask_days": false, "titles": 0}, {"name": "Get 8 hours of sleep", "rating": 2, "days": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"], "ask_days": false, "titles": 0}]},
  {"name": "King of My Castle", "about": "Your castle, your rules, your dishes.", "quests": [{"name": "Cook a meal", "rating": 2, "days": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"], "ask_days": false, "titles": 0}, {"name": "Do the dishes", "rating": 1, "days": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"], "ask_days": false, "titles": 0}, {"name": "Journal", "rating": 1, "days": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"], "ask_days": false, "titles": 0}, {"name": "Clean your room", "rating": 2, "days": ["sat"], "ask_days": false, "titles": 0}, {"name": "Fold clothes", "rating": 1, "days": ["sun"], "ask_days": false, "titles": 0}]},
  {"name": "Socialite", "about": "Text them back. Yes, today.", "quests": [{"name": "Call family", "rating": 1, "days": ["sun"], "ask_days": false, "titles": 0}, {"name": "Hang out with friends", "rating": 2, "days": ["sat"], "ask_days": false, "titles": 0}, {"name": "Message someone you miss", "rating": 1, "days": [], "ask_days": false, "titles": 0}]},
];
// Copied from rules/src/rules/shop.py.
const SHOP = [
  {"id": "man", "name": "Male", "kind": "character", "price": 0, "group": null},
  {"id": "woman", "name": "Female", "kind": "character", "price": 0, "group": null},
  {"id": "wolf", "name": "Wolf", "kind": "character", "price": 300, "group": null},
  {"id": "hoodie", "name": "Blank hoodie", "kind": "top", "price": 0, "group": null},
  {"id": "tee", "name": "Stripe tee", "kind": "top", "price": 60, "group": null},
  {"id": "tank", "name": "Red tank", "kind": "top", "price": 90, "group": null},
  {"id": "longsleeve", "name": "Green long sleeve", "kind": "top", "price": 120, "group": null},
  {"id": "steel", "name": "Steel", "kind": "background", "price": 0, "group": "Basic"},
  {"id": "graphite", "name": "Graphite", "kind": "background", "price": 0, "group": "Basic"},
  {"id": "crimson", "name": "Crimson", "kind": "background", "price": 0, "group": "Basic"},
  {"id": "philadelphia", "name": "Philadelphia", "kind": "background", "price": 100, "group": "Around the world"},
  {"id": "new-york", "name": "New York", "kind": "background", "price": 150, "group": "Around the world"},
  {"id": "paris", "name": "Paris", "kind": "background", "price": 150, "group": "Around the world"},
  {"id": "giza", "name": "Giza", "kind": "background", "price": 150, "group": "Around the world"},
  {"id": "tokyo", "name": "Tokyo", "kind": "background", "price": 200, "group": "Around the world"},
  {"id": "retro-grid", "name": "Retro Grid", "kind": "background", "price": 150, "group": "Straight out of a story"},
  {"id": "center-court", "name": "Center Court", "kind": "background", "price": 200, "group": "Straight out of a story"},
  {"id": "night-watch", "name": "Night Watch", "kind": "background", "price": 200, "group": "Straight out of a story"},
  {"id": "neon-district", "name": "Neon District", "kind": "background", "price": 250, "group": "Straight out of a story"},
  {"id": "final-form", "name": "Final Form", "kind": "background", "price": 250, "group": "Straight out of a story"},
];

// Copied from rules/src/rules/badges.py.
const BADGES = [
  ["payday", "Payday!", "Go to work on 10 days.", "work", 10, "work", "Payday! item"],
  ["online", "Online", "Finish your first quest.", "done", 1, "check"],
  ["functional", "Functional", "Finish 10 quests.", "done", 10, "check"],
  ["relentless", "Relentless", "Finish 50 quests.", "done", 50, "check"],
  ["locked-in", "Locked In", "Finish a repeating quest 7 times in a row.", "streak", 7, "flame"],
  ["unbroken", "Unbroken", "Finish a repeating quest 30 times in a row.", "streak", 30, "flame"],
  ["rising", "Rising", "Reach level 5.", "level", 5, "star"],
  ["ascended", "Ascended", "Reach level 10.", "level", 10, "star"],
  ["scholar", "Scholar", "Go to class or study on 20 days.", "school", 20, "school"],
  ["book-worm", "Book Worm", "Read on 10 days.", "read", 10, "book"],
  ["athlete", "Athlete", "Go to the gym or work out on 10 days.", "gym", 10, "gym"],
  ["first-purchase", "First Purchase", "Buy something in the shop.", "bought", 1, "coin"],
].map(([id, name, about, counts, goal, icon, unlocks]) => ({ id, name, about, counts, goal, icon, unlocks }));
const KINDS = {
  work: /\bshifts?\b|\bovertime\b|\b(go|going) to work\b|\bwork (a|at|from)\b/i,
  school: /\bclass\b|\blecture\b|\bstudy(ing)?\b/i, read: /\bread(ing)?\b/i, gym: /\bgym\b|\bwork ?out\b/i,
};

const pad = (number) => String(number).padStart(2, "0");
const weekday = (date) => WEEK[new Date(`${date}T12:00:00`).getDay()];

export function createSampleApi({ newPlayer }) {
  const now = new Date();
  const today = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
  const everyDay = WEEK;
  const plans = {};
  const look = { character: "man", top: "hoodie", background: "steel" };
  const introduction = { username: newPlayer ? null : "Player One", intro_done: !newPlayer };
  let quests = [];
  let history = [];
  let nextId = 1;
  let paydayUntil = null, paydaysUsed = 0;
  // What the level 3 player did before today.
  const past = newPlayer ? { done: 0, work: 0, school: 0, read: 0, gym: 0 } : { done: 14, work: 10, school: 5, read: 2, gym: 6 };

  function record(key, reason, xp, coins) {
    history = [{ key, reason, xp, coins }, ...history];
  }

  function addPlan(name, rating, days, start_time, first = today, streak = 0) {
    const id = `plan${nextId++}`;
    plans[id] = { streak, days };
    for (let ahead = 0; ahead < 7; ahead++) {
      const date = addDays(today, ahead);
      if (date >= first && days.includes(weekday(date))) quests.push({ id: `${id}:${date}`, name, rating, date, start_time, plan_id: id, result: null });
    }
  }

  function addOnce(name, rating, date, start_time, titles = 0) {
    quests.push({ id: `quest${nextId++}`, name, rating, date, start_time, plan_id: null, result: null, titles: Array(titles).fill("") });
  }

  if (!newPlayer) {
    addPlan("Go to the gym", 2, everyDay, null, today, 6);
    addPlan("Study for an hour", 3, everyDay, "19:00", today, 3);
    addOnce("Work a shift", 4, today, "16:00");
    addOnce("Do laundry", 1, today, null);
    addOnce("Take an exam", 5, addDays(today, 4), "10:00");
    record("start", "Before today", 340, 335);
    ["Study for an hour", "Go to the gym", "Go to class"].forEach((name, index) => record(`old${index}`, `${name}: done`, [30, 20, 30][index], [15, 10, 15][index]));
  }

  function state() {
    const total = (field) => history.reduce((sum, entry) => sum + entry[field], 0);
    const xp = total("xp");
    let level = 1, reached = 0, size = 100;
    while (xp >= reached + size) { reached += size; size += 50; level += 1; }
    const streakOf = (quest) => plans[quest.plan_id].streak + quests.filter((other) => other.plan_id === quest.plan_id && other.result === "done").length;
    const finished = quests.filter((quest) => quest.result === "done");
    const progress = { ...past, done: past.done + finished.length, level, bought: history.filter((entry) => entry.key.startsWith("buy ")).length };
    for (const kind in KINDS) progress[kind] += new Set(finished.filter((quest) => KINDS[kind].test(quest.name)).map((quest) => quest.date)).size;
    const shown = quests.map((quest) => ({
      ...quest, ...RATINGS[quest.rating - 1], xp_gained: RATINGS[quest.rating - 1].xp_gained * (paydayUntil ? 2 : 1), can_undo: Boolean(quest.result),
      days: quest.plan_id ? plans[quest.plan_id].days : [], streak: quest.plan_id ? streakOf(quest) : null,
    }));
    progress.streak = Math.max(0, ...shown.map((quest) => quest.streak ?? 0));
    return {
      badges: BADGES.map((badge) => ({ ...badge, progress: Math.min(progress[badge.counts], badge.goal), earned: progress[badge.counts] >= badge.goal })),
      payday: { ready: Math.max(0, Math.floor(progress.work / 10) - paydaysUsed), active_until: paydayUntil, days_to_next: 10 - (progress.work % 10) },
      date: today, quests: shown.sort((a, b) => `${a.date}${a.start_time ?? "99"}`.localeCompare(`${b.date}${b.start_time ?? "99"}`)), history, just_missed: [],
      player: { xp, coins: total("coins"), level, level_xp: xp - reached, level_size: size, xp_to_next: reached + size - xp, best_streak: Math.max(0, ...shown.map((quest) => quest.streak ?? 0)), ...look, ...introduction },
      shop: SHOP.map((item) => ({ ...item, owned: !item.price || history.some((entry) => entry.key === `buy ${item.id}`), in_use: look[item.kind] === item.id })),
    };
  }

  const add = ({ name, rating, date, start_time, repeat_days, titles }) => (repeat_days.length ? addPlan(name, rating, repeat_days, start_time, date) : addOnce(name, rating, date, start_time, titles));
  const find = (id) => quests.find((quest) => quest.id === id);
  const answer = (change) => async (...values) => { change(...values); return state(); };
  const item = (id) => SHOP.find((other) => other.id === id);

  return {
    choices: async () => ({ activities: ACTIVITIES, starter_logs: STARTER_LOGS, ratings: RATINGS }),
    open: answer(() => {}),
    setUsername: answer((username) => { check(username, true); introduction.username = username.trim(); }),
    finishIntro: answer(() => { introduction.intro_done = true; }),
    add: answer((quest) => { check(quest.name); add(quest); }),
    addMany: answer((quests) => { quests.forEach((quest) => check(quest.name)); quests.forEach(add); }),
    setTitles: answer((id, titles) => { titles.forEach((title) => check(title)); find(id).titles = titles; }),
    setResult: answer((id, result) => {
      const quest = find(id), reward = RATINGS[quest.rating - 1];
      quest.result = result;
      record(id, `${quest.name}: ${result}`, result === "done" ? reward.xp_gained * (paydayUntil ? 2 : 1) : 0, result === "done" ? reward.coins : 0);
    }),
    undo: answer((id) => {
      if (history.reduce((sum, entry) => sum + entry.coins, 0) < history.find((entry) => entry.key === id).coins) throw new Error("You already spent the coins from this quest.");
      find(id).result = null;
      history = history.filter((entry) => entry.key !== id);
    }),
    move: answer((id, date) => { find(id).date = date; }),
    stopRepeating: answer((planId) => { quests = quests.filter((quest) => quest.plan_id !== planId || quest.date <= today); }),
    buy: answer((id) => { record(`buy ${id}`, `Bought: ${item(id).name}`, 0, -item(id).price); look[item(id).kind] = id; }),
    usePayday: answer(() => { paydaysUsed += 1; paydayUntil = new Date(Date.now() + 864e5).toISOString(); record("payday", "Payday! used: 2X XP for 24 hours", 0, 0); }),
    use: answer((id) => { look[item(id).kind] = id; }),
  };
}
