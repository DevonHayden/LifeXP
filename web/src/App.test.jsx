import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import App from "./App.jsx";

afterEach(cleanup);
window.scrollTo = () => {};

const shift = {
  id: "shift", name: "Work a shift", date: "2027-01-14", start_time: "17:00", rating: 4, rank: "B",
  xp_gained: 40, xp_lost: 20, coins: 20, result: null, can_undo: false,
  plan_id: null, days: [], streak: null,
};
const laundry = { ...shift, id: "laundry", name: "Do laundry", date: "2027-01-13", start_time: null, rating: 1, rank: "E" };
const exam = { ...shift, id: "exam", name: "Take an exam", date: "2027-01-20", start_time: null, rating: 5, rank: "A" };

const gym = { ...shift, id: "gym:2027-01-14", name: "Work out", plan_id: "gym", days: ["mon", "thu"], streak: 6 };

const shop = [
  { id: "man", name: "Male", kind: "character", price: 0, owned: true, in_use: true },
  { id: "wolf", name: "Wolf", kind: "character", price: 300, owned: false, in_use: false },
  { id: "hoodie", name: "Blank hoodie", kind: "top", price: 0, owned: true, in_use: false },
  { id: "tee", name: "Stripe tee", kind: "top", price: 30, owned: false, in_use: false },
  { id: "steel", name: "Steel", kind: "background", group: "Basic", price: 0, owned: true, in_use: true },
  { id: "tokyo", name: "Tokyo", kind: "background", group: "Around the world", price: 20, owned: false, in_use: false },
];

const player = {
  xp: 70, coins: 35, level: 1, level_xp: 70, level_size: 100, xp_to_next: 30,
  best_streak: 6, character: "man", top: "hoodie", background: "steel",
  username: "Night Owl", intro_done: true,
};

const game = (changes = {}) => ({
  date: "2027-01-14",
  quests: [laundry, shift, exam],
  history: [],
  just_missed: [],
  player,
  shop,
  badges: [{ id: "online", name: "Online", about: "Finish your first quest.", goal: 1, progress: 0, earned: false, icon: "check" }],
  payday: { ready: 0, active_until: null, days_to_next: 3 },
  ...changes,
});

const choices = {
  activities: [{ name: "Go to class", category: "School", rating: 3 }],
  starter_logs: [{
    name: "Scholar", about: "Attend.", quests: [
      { name: "Go to class", rating: 3, days: [], ask_days: true, titles: 0 },
      { name: "Work a shift", rating: 3, days: [], ask_days: false, titles: 0 },
      { name: "Find 2 books", rating: 2, days: [], ask_days: false, titles: 2 },
    ],
  }],
  ratings: [
    { rating: 2, rank: "D", xp_gained: 20, xp_lost: 10, coins: 10 },
    { rating: 3, rank: "C", xp_gained: 30, xp_lost: 15, coins: 15 },
  ],
};

async function start(calls = {}) {
  const api = {
    choices: vi.fn().mockResolvedValue(choices),
    open: vi.fn().mockResolvedValue(game()),
    ...calls,
  };
  render(<App api={api} />);
  await screen.findByText("Quest log");
  return api;
}

const button = (name) => screen.getByRole("button", { name });
const says = (text) => waitFor(() => expect(screen.getByRole("status").textContent).toBe(text));

test("today's and later quests are shown apart", async () => {
  await start();
  expect(screen.getByText("Yesterday, last chance today")).toBeTruthy();
  const later = screen.getByText("Coming up").closest("details");
  expect(within(later).getByText("Take an exam")).toBeTruthy();
  expect(within(later).queryByText("Work a shift")).toBeNull();
  expect(screen.getByText("30 XP to level 2")).toBeTruthy();
});

test("finishing a quest shows what the server answered", async () => {
  const after = game({
    quests: [{ ...shift, result: "done", can_undo: true }],
    player: { ...player, xp: 110, coins: 55, level: 2, level_xp: 10, level_size: 150, xp_to_next: 140 },
  });
  const api = await start({ setResult: vi.fn().mockResolvedValue(after) });
  fireEvent.click(button("Finish Work a shift"));
  await says("Level up. You are now level 2.");
  expect(api.setResult).toHaveBeenCalledWith("shift", "done");
  expect(screen.getByText("140 XP to level 3")).toBeTruthy();
  await waitFor(() => expect(document.activeElement).toBe(button("Undo Work a shift")));
});

test("cancelling and undoing", async () => {
  const cancelled = game({ quests: [{ ...shift, result: "cancelled", can_undo: true }] });
  const api = await start({
    setResult: vi.fn().mockResolvedValue(cancelled),
    undo: vi.fn().mockResolvedValue(game()),
  });
  fireEvent.click(button("More for Work a shift"));
  fireEvent.click(button("Cancel quest"));
  await says("Work a shift cancelled. No XP lost.");
  await waitFor(() => expect(button("Undo Work a shift").disabled).toBe(false));
  fireEvent.click(button("Undo Work a shift"));
  await says("Work a shift reopened.");
  expect(api.undo).toHaveBeenCalledWith("shift");
});

test("moving a quest suggests the next day", async () => {
  const api = await start({ move: vi.fn().mockResolvedValue(game()) });
  fireEvent.click(button("More for Work a shift"));
  fireEvent.click(button("Move"));
  expect(screen.getByLabelText("Move to").value).toBe("2027-01-15");
  fireEvent.click(button("Move quest"));
  await says("Work a shift moved to Friday, January 15.");
  expect(api.move).toHaveBeenCalledWith("shift", "2027-01-15");
});

test("a common activity fills in the name and rating", async () => {
  const api = await start({ add: vi.fn().mockResolvedValue(game()) });
  fireEvent.click(button("Add a quest"));
  fireEvent.change(screen.getByLabelText("Common activities"), { target: { value: "Go to class" } });
  fireEvent.change(screen.getByLabelText("Hour"), { target: { value: "9" } });
  fireEvent.change(screen.getByLabelText("Minutes"), { target: { value: "30" } });
  fireEvent.click(button("Add quest"));
  await says("Go to class logged for Thursday, January 14.");
  expect(api.add).toHaveBeenCalledWith({ name: "Go to class", rating: 3, date: "2027-01-14", start_time: "09:30", repeat_days: [] });
  expect(button("Add a quest")).toBeTruthy();
});

test("a refusal is shown and nothing changes", async () => {
  await start({ setResult: vi.fn().mockRejectedValue(new Error("The time to mark this quest has passed.")) });
  fireEvent.click(button("Finish Do laundry"));
  await says("The time to mark this quest has passed.");
  expect(button("Finish Do laundry")).toBeTruthy();
});

test("yesterday's finished quests are tucked away", async () => {
  await start({ open: vi.fn().mockResolvedValue(game({ quests: [{ ...laundry, result: "done", can_undo: true }, shift] })) });
  expect(screen.getByText("Do laundry").closest("details")).toBeTruthy();
  expect(screen.getByText("Work a shift").closest("details")).toBeNull();
});

test("quests missed since last time are announced", async () => {
  await start({ open: vi.fn().mockResolvedValue(game({ just_missed: [{ xp: -20 }, { xp: -5 }] })) });
  expect(screen.getByRole("status").textContent).toBe("2 quests missed. −25 XP. Noted.");
});

test("ratings can switch between stars and ranks", async () => {
  await start();
  expect(screen.getByLabelText("Rank B")).toBeTruthy();
  fireEvent.click(button("Stars"));
  expect(screen.queryByLabelText("Rank B")).toBeNull();
  expect(screen.getByLabelText("4 out of 5 stars")).toBeTruthy();
});

test("arrow keys move between quests", async () => {
  await start();
  button("Finish Do laundry").focus();
  fireEvent.keyDown(document.activeElement, { key: "ArrowDown" });
  expect(document.activeElement).toBe(button("Finish Work a shift"));
});

test("each quest shows what it earns, what missing it costs and its streak", async () => {
  await start({ open: vi.fn().mockResolvedValue(game({ quests: [gym, shift] })) });
  const card = within(screen.getByText("Work out").closest("li"));
  expect(card.getByText("+40 XP")).toBeTruthy();
  expect(card.getByText("−20 XP if missed")).toBeTruthy();
  expect(card.getByTitle("6 times in a row")).toBeTruthy();
  expect(card.getByRole("button", { name: /Share Work out/ }).disabled).toBe(true);
  expect(within(screen.getByText("Work a shift").closest("li")).queryByTitle(/in a row/)).toBeNull();
});

test("adding a repeating quest needs at least one day", async () => {
  const api = await start({ add: vi.fn().mockResolvedValue(game()) });
  fireEvent.click(button("Add a quest"));
  fireEvent.change(screen.getByLabelText("Quest name"), { target: { value: "Read" } });
  fireEvent.click(screen.getByLabelText("Repeats"));
  expect(button("Add quest").disabled).toBe(true);
  fireEvent.click(screen.getByLabelText("Mon"));
  fireEvent.click(button("Add quest"));
  await says("Read logged. Repeats: Mon.");
  expect(api.add.mock.calls[0][0].repeat_days).toEqual(["mon"]);
});

test("stopping a repeating quest asks first", async () => {
  const api = await start({
    open: vi.fn().mockResolvedValue(game({ quests: [gym] })),
    stopRepeating: vi.fn().mockResolvedValue(game()),
  });
  fireEvent.click(button("More for Work out"));
  fireEvent.click(button("Stop repeating"));
  expect(api.stopRepeating).not.toHaveBeenCalled();
  fireEvent.click(button("Stop repeating"));
  await says("Work out will not repeat.");
  expect(api.stopRepeating).toHaveBeenCalledWith("gym");
});

const newPlayer = { ...player, xp: 0, coins: 0, username: null, intro_done: false };

test("a new player is greeted, names themselves and is guided to a first quest", async () => {
  const named = { ...newPlayer, username: "Night Owl" };
  const api = {
    choices: vi.fn().mockResolvedValue(choices),
    open: vi.fn().mockResolvedValue(game({ quests: [], player: newPlayer })),
    setUsername: vi.fn().mockResolvedValue(game({ quests: [], player: named })),
    add: vi.fn().mockResolvedValue(game({ quests: [shift], player: named })),
    finishIntro: vi.fn().mockResolvedValue(game({ quests: [shift] })),
  };
  render(<App api={api} />);
  fireEvent.change(await screen.findByLabelText("Username"), { target: { value: "Night Owl" } });
  fireEvent.click(button("Continue"));
  for (let slide = 1; slide <= 5; slide++) {
    await screen.findByLabelText(`Slide ${slide} of 5`);
    fireEvent.click(button("Next"));
  }
  expect(screen.getByText(/Welcome, Night Owl/)).toBeTruthy();
  fireEvent.click(button("Enter LifeXP"));

  // Nothing is explained until the player clicks the part that flashes.
  expect(screen.queryByRole("button", { name: "Next" })).toBeNull();
  fireEvent.click(button("Select your level"));
  fireEvent.click(button("Next"));
  fireEvent.click(button("Shop")); // not yet: the tour only lets its own step be used
  expect(screen.getByText("Quest log")).toBeTruthy();
  fireEvent.click(button("Select your character"));
  fireEvent.click(button("Next"));
  fireEvent.click(button("Add a quest"));
  await screen.findByRole("dialog", { name: "Define the quest" });
  fireEvent.change(screen.getByLabelText("Quest name"), { target: { value: "Work a shift" } });
  fireEvent.click(button("Add quest"));
  fireEvent.click(await screen.findByRole("button", { name: "Select your quest" }));
  fireEvent.click(button("Next"));
  fireEvent.click(button("Shop"));
  fireEvent.click(button("Select the wolf"));
  fireEvent.click(button("Next"));
  fireEvent.click(button("Badges"));
  fireEvent.click(button("Select Payday!"));
  fireEvent.click(button("Next"));
  fireEvent.click(button("Home"));
  fireEvent.click(button("Start playing"));
  await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  expect(api.finishIntro).toHaveBeenCalledOnce();
});

test("a player who left partway goes back to the tour", async () => {
  await start({ open: vi.fn().mockResolvedValue(game({ player: { ...newPlayer, username: "Night Owl" } })) });
  expect(screen.getByRole("button", { name: "Select your level" })).toBeTruthy();
});

test("the introduction can be replayed and left at any time", async () => {
  const api = await start({ finishIntro: vi.fn(), setUsername: vi.fn().mockResolvedValue(game()) });
  expect(screen.queryByRole("dialog")).toBeNull();
  fireEvent.click(button("Guide"));
  expect(screen.getByLabelText("Username").value).toBe("Night Owl");
  fireEvent.click(button("Leave"));
  expect(screen.getByText("Quest log")).toBeTruthy();
  expect(api.finishIntro).not.toHaveBeenCalled();
});

test("the shop sells what you can afford", async () => {
  const api = await start({ buy: vi.fn().mockResolvedValue(game()) });
  fireEvent.click(button("Shop"));
  expect(button("Need 265 more").disabled).toBe(true);
  fireEvent.click(button("Buy Stripe tee"));
  await says("Stripe tee acquired. In use now.");
  expect(api.buy).toHaveBeenCalledWith("tee");
});

test("the picture button on the player leads to the backgrounds", async () => {
  const api = await start({ buy: vi.fn().mockResolvedValue(game({ player: { ...player, background: "tokyo" } })) });
  const scroll = (Element.prototype.scrollIntoView = vi.fn()); // the test browser cannot scroll
  fireEvent.click(button("Change background"));
  await waitFor(() => expect(scroll).toHaveBeenCalled());
  expect(screen.getByRole("heading", { name: "Around the world" })).toBeTruthy();
  fireEvent.click(button("Buy Tokyo"));
  await says("Tokyo acquired. In use now.");
  expect(api.buy).toHaveBeenCalledWith("tokyo");
  expect(document.querySelector(".hero > .background").getAttribute("src")).toContain("tokyo");
});

test("a ready-made log is adjusted, then added at once", async () => {
  const addMany = vi.fn().mockResolvedValue(game());
  await start({ addMany });
  fireEvent.click(button("Add a quest"));
  fireEvent.click(button("Ready-made log"));
  fireEvent.click(button(/^Scholar/));
  // Work a shift is already open in the quest log, so it starts unticked.
  expect(screen.getByText("Already in your log.")).toBeTruthy();
  expect(button("Add 2 quests").disabled).toBe(true);
  expect(screen.getByText("Choose days for: Go to class.")).toBeTruthy();
  fireEvent.click(screen.getAllByLabelText("Tue")[0]);
  fireEvent.change(screen.getByLabelText("Name for Go to class"), { target: { value: "Calc II" } });
  fireEvent.click(button("Add 2 quests"));
  await says("2 quests logged. Begin.");
  const shared = { date: "2027-01-14", start_time: null };
  expect(addMany).toHaveBeenCalledWith([
    { ...shared, name: "Calc II", rating: 3, repeat_days: ["tue"], titles: 0 },
    { ...shared, name: "Find 2 books", rating: 2, repeat_days: [], titles: 2 },
  ]);
  expect(screen.queryByRole("button", { name: "Ready-made log" })).toBeNull();
});

test("titles can be filled in on the quest", async () => {
  const hunt = { ...shift, id: "hunt", name: "Find 2 books", titles: ["Dune", ""] };
  const setTitles = vi.fn().mockResolvedValue(game({ quests: [{ ...hunt, titles: ["Dune", "Redwall"] }] }));
  await start({ open: vi.fn().mockResolvedValue(game({ quests: [hunt] })), setTitles });
  fireEvent.change(screen.getByLabelText("Title 2 for Find 2 books"), { target: { value: "Redwall" } });
  fireEvent.click(button("Save titles"));
  await says("Titles recorded.");
  expect(setTitles).toHaveBeenCalledWith("hunt", ["Dune", "Redwall"]);
  expect(screen.queryByRole("button", { name: "Save titles" })).toBeNull();
});

test("a time can be picked from the lists or typed", async () => {
  const api = await start({ add: vi.fn().mockResolvedValue(game()) });
  fireEvent.click(button("Add a quest"));
  const hour = screen.getByLabelText("Hour"), minutes = screen.getByLabelText("Minutes");
  expect([hour.placeholder, minutes.placeholder, button(/^AM/).textContent]).toEqual(["--", "--", "AM"]);
  fireEvent.click(button("Choose a time"));
  fireEvent.click(within(screen.getByRole("group", { name: "Hours" })).getByText("05"));
  fireEvent.click(button("PM"));
  expect([hour.value, minutes.value]).toEqual(["05", "00"]);
  // Typing 17 means 5 PM.
  fireEvent.change(hour, { target: { value: "17" } });
  fireEvent.blur(hour);
  expect(hour.value).toBe("05");
  fireEvent.change(screen.getByLabelText("Quest name"), { target: { value: "Shift" } });
  fireEvent.click(button("Add quest"));
  await waitFor(() => expect(api.add.mock.calls[0][0].start_time).toBe("17:00"));
});

test("badges are announced, and Payday! can be used", async () => {
  const badges = [{ ...game().badges[0], progress: 1, earned: true }];
  const payday = { ready: 1, active_until: null, days_to_next: 10 };
  const api = await start({
    setResult: vi.fn().mockResolvedValue(game({ badges, payday })),
    usePayday: vi.fn().mockResolvedValue(game({ badges, payday: { ...payday, ready: 0, active_until: "2027-01-15T22:00:00Z" } })),
  });
  fireEvent.click(button("Finish Work a shift"));
  await says("Work a shift complete. +40 XP. +20 coins. Badge earned: Online.");
  fireEvent.click(button("Badges"));
  expect(screen.getByText("1 of 1 earned.")).toBeTruthy();
  fireEvent.click(button("Use Payday!"));
  await says("Payday! active. 2X XP for 24 hours.");
  expect(button("Active").disabled).toBe(true);
  expect(api.usePayday).toHaveBeenCalledOnce();
});

const signedOut = () => Object.assign(new Error("Sign in to continue."), { signedOut: true });

test("a visitor creates an account and gets the slides", async () => {
  const open = vi.fn().mockRejectedValueOnce(signedOut()).mockResolvedValue(game({ player: { ...newPlayer, username: "Night Owl" } }));
  const createAccount = vi.fn().mockRejectedValueOnce(new Error("That username is taken.")).mockResolvedValue({});
  render(<App api={{ choices: vi.fn().mockResolvedValue(choices), open, createAccount }} />);
  fireEvent.change(await screen.findByLabelText("Username"), { target: { value: "Night Owl" } });
  fireEvent.change(screen.getByLabelText(/^Password/), { target: { value: "correct horse" } });
  fireEvent.click(button("Create account"));
  await says("That username is taken.");
  fireEvent.click(button("Create account"));
  expect(await screen.findByRole("img", { name: "Slide 1 of 5" })).toBeTruthy();
  expect(createAccount).toHaveBeenLastCalledWith("Night Owl", "correct horse");
});

test("signing out leads back to signing in", async () => {
  const api = await start({ signOut: vi.fn().mockResolvedValue({}), signIn: vi.fn().mockResolvedValue({}) });
  fireEvent.click(button("Sign out"));
  fireEvent.click(await screen.findByRole("button", { name: "I have an account" }));
  fireEvent.change(screen.getByLabelText("Username"), { target: { value: "Night Owl" } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: "correct horse" } });
  fireEvent.click(button("Sign in"));
  await screen.findByText("Quest log");
  expect(api.signIn).toHaveBeenCalledWith("Night Owl", "correct horse");
});

test("a session that ended asks to sign in again", async () => {
  await start({ setResult: vi.fn().mockRejectedValue(signedOut()) });
  fireEvent.click(button("Finish Work a shift"));
  expect(await screen.findByRole("button", { name: "Create account" })).toBeTruthy();
});
