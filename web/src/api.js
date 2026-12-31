// Every call to the Python server. Changes answer with the whole updated game.

async function call(path, body) {
  const response = await fetch(`/api/${path}`, body && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).catch(() => null);
  const answer = await response?.json().catch(() => null);
  if (response?.ok && answer) return answer;
  // The rules explain a refusal in words. Anything else is a problem in LifeXP.
  if (typeof answer?.detail === "string") throw Object.assign(new Error(answer.detail), { signedOut: response.status === 401 });
  throw new Error("LifeXP isn't answering. Check your connection, then refresh this page.");
}

export const api = {
  choices: () => call("choices"),
  open: () => call("open", { time_zone: Intl.DateTimeFormat().resolvedOptions().timeZone }),
  createAccount: (username, password) => call("account", { username, password }),
  signIn: (username, password) => call("session", { username, password }),
  signOut: () => call("session/end", {}),
  setUsername: (username) => call("username", { username }),
  finishIntro: () => call("introduction/finish", {}),
  add: (quest) => call("quests", quest),
  addMany: (quests) => call("quests/many", { quests }),
  setTitles: (id, titles) => call(`quests/${id}/titles`, { titles }),
  setResult: (id, result) => call(`quests/${id}/result`, { result }),
  undo: (id) => call(`quests/${id}/undo`, {}),
  stopRepeating: (planId) => call(`plans/${planId}/stop`, {}),
  buy: (itemId) => call(`shop/${itemId}/buy`, {}),
  use: (itemId) => call(`shop/${itemId}/use`, {}),
  usePayday: () => call("items/payday/use", {}),
  move: (id, date) => call(`quests/${id}/move`, { date }),
};
