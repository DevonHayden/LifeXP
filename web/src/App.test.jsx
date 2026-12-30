import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import App from "./App.jsx";
import { createSampleApi } from "./sampleApi.js";

afterEach(cleanup);

const names = ["Do laundry", "Calc II", "Data Structures", "Go to the gym", "Work a shift"];
const finish = (name) => fireEvent.click(screen.getByRole("button", { name: `Finish ${name}` }));

test("finishing every quest adds XP and coins and levels up", () => {
  render(<App />);
  expect(screen.getByText("80 of 200 XP to level 4")).toBeTruthy();
  names.forEach(finish);
  expect(screen.getByRole("status").textContent).toBe("Level up! You reached level 4.");
  expect(screen.getByText("10 of 250 XP to level 5")).toBeTruthy();
  expect(screen.getByText("All quests settled")).toBeTruthy();
});

test("the same quest only counts once", () => {
  const api = createSampleApi();
  const first = api.setResult("shift-1", "done");
  expect(api.setResult("shift-1", "done")).toEqual(first);
});

test("excusing a quest changes no XP", () => {
  render(<App />);
  fireEvent.click(screen.getByRole("button", { name: "Excuse Calc II" }));
  expect(screen.getByText("80 of 200 XP to level 4")).toBeTruthy();
  expect(screen.getByText("Excused")).toBeTruthy();
});

test("ratings can switch between stars and ranks", () => {
  render(<App />);
  fireEvent.click(screen.getByRole("button", { name: "Ranks" }));
  expect(screen.queryByLabelText("4 out of 5 stars")).toBeNull();
  expect(screen.getByLabelText("Rank B")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Stars" }));
  expect(screen.queryByLabelText("Rank B")).toBeNull();
});

test("arrow keys move between quests", () => {
  render(<App />);
  const first = screen.getByRole("button", { name: "Finish Do laundry" });
  first.focus();
  fireEvent.keyDown(first, { key: "ArrowDown" });
  expect(document.activeElement).toBe(screen.getByRole("button", { name: "Finish Calc II" }));
});
