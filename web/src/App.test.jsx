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
];

const player = {
  xp: 70, coins: 35, level: 1, level_xp: 70, level_size: 100, xp_to_next: 30,
  best_streak: 6, character: "man", top: "hoodie",
};

const game = (changes = {}) => ({
  date: "2027-01-14",
  quests: [laundry, shift, exam],
  history: [],
  just_missed: [],
  player,
  shop,
  ...changes,
});

const choices = {
  activities: [{ name: "Go to class", category: "School", rating: 3 }],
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
  await says("Level up! You reached level 2.");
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
  await says("Work a shift cancelled. You didn't lose any XP.");
  await waitFor(() => expect(button("Undo Work a shift").disabled).toBe(false));
  fireEvent.click(button("Undo Work a shift"));
  await says("Work a shift is open again.");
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
  fireEvent.change(screen.getByLabelText("Time, if it has one"), { target: { value: "09:30" } });
  fireEvent.click(button("Add quest"));
  await says("Go to class added for Thursday, January 14.");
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
  expect(screen.getByRole("status").textContent).toBe("You missed 2 quests: −25 XP.");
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
  await says("Read added. Repeats: Mon.");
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
  await says("Work out won't repeat any more.");
  expect(api.stopRepeating).toHaveBeenCalledWith("gym");
});

test("a new player picks a character first", async () => {
  const api = await start({
    open: vi.fn().mockResolvedValue(game({ player: { ...player, character: null } })),
    use: vi.fn().mockResolvedValue(game()),
  });
  fireEvent.click(button(/Male$/));
  await says("Male character chosen.");
  expect(api.use).toHaveBeenCalledWith("man");
  expect(screen.getByAltText("Male character")).toBeTruthy();
});

test("the shop sells what you can afford", async () => {
  const api = await start({ buy: vi.fn().mockResolvedValue(game()) });
  fireEvent.click(button("Shop"));
  expect(button("Need 265 more").disabled).toBe(true);
  fireEvent.click(button("Buy Stripe tee"));
  await says("Stripe tee is yours, and it's in use.");
  expect(api.buy).toHaveBeenCalledWith("tee");
});
