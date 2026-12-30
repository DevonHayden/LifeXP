// Stands in for the real API until it exists. The XP numbers come from the
// Python rules, through tools/export_sample.py. The real API replaces this file.
import sample from "./sample-data.json";

export function createSampleApi() {
  const history = [...sample.history];
  const quests = sample.quests.map((quest) => ({ ...quest }));

  function today() {
    const xp = history.reduce((total, entry) => total + entry.xp, 0);
    const level = sample.level_starts.filter((start) => start <= xp).length;
    return {
      date: sample.today,
      quests: quests.map((quest) => ({ ...quest })),
      history: [...history],
      player: {
        name: "Player One",
        xp,
        coins: history.reduce((total, entry) => total + entry.coins, 0),
        level,
        level_start_xp: sample.level_starts[level - 1],
        next_level_xp: sample.level_starts[level],
      },
    };
  }

  function setResult(questId, result) {
    const quest = quests.find(({ id }) => id === questId);
    if (!quest) throw new Error(`No quest with id ${questId}`);
    if (quest.result === null) {
      quest.result = result;
      const done = result === "done";
      history.push({
        key: `quest:${quest.id}`,
        xp: done ? quest.xp_gained : 0,
        coins: done ? quest.coins : 0,
        reason: `${quest.name}: ${result}`,
      });
    }
    return today();
  }

  return { today, setResult };
}
