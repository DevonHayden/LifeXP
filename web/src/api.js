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
  if (typeof answer?.detail === "string") throw new Error(answer.detail);
  throw new Error("LifeXP's server isn't answering. Check the terminal where it's running, then refresh this page.");
}

export const api = {
  choices: () => call("choices"),
  open: () => call("open", { time_zone: Intl.DateTimeFormat().resolvedOptions().timeZone }),
  add: (quest) => call("quests", quest),
  setResult: (id, result) => call(`quests/${id}/result`, { result }),
  undo: (id) => call(`quests/${id}/undo`, {}),
  move: (id, date) => call(`quests/${id}/move`, { date }),
};
