// The word check from rules/src/rules/content.py, for the preview only.
import lists from "../../rules/src/rules/blocked_words.json";

const unscramble = (word) => word.replace(/[a-z]/g, (letter) => String.fromCharCode(((letter.charCodeAt(0) - 84) % 26) + 97));
const words = Object.fromEntries(Object.entries(lists).map(([name, list]) => [name, list.map(unscramble)]));
const anyOf = (list) => list.map((word) => [...word].map((letter) => (letter === " " ? "\\s+" : `${letter}+`)).join("")).join("|");
const allowed = new RegExp(`\\b(?:${words.allowed.join("|")})`, "g");
const blocked = new RegExp(`${anyOf(words.inside)}|\\b(?:${anyOf(words.whole)})(?:e?s|z)?\\b|\\b(?:${words.threats.join("|")})\\s+(?:all\\s+)?(?:the\\s+|those\\s+)?(?:${words.groups.join("|")})\\b`);
const inUsernames = new RegExp(anyOf(words.username));
const crisis = new RegExp(`\\b(?:${anyOf(words.crisis)})\\b`);
const symbols = { 0: "o", 1: "i", 3: "e", 4: "a", 5: "s", 7: "t", "@": "a", $: "s", "!": "i", "|": "l", "*": "" };

export function check(text, username = false) {
  const plain = text.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase();
  const swapped = plain.split(/\s+/).map((word) => (/[a-z]/.test(word) ? word.replace(/[013457@$!|*]/g, (symbol) => symbols[symbol]) : word)).join(" ");
  for (const version of [plain, swapped]) {
    let letters = version.replaceAll("'", "").replace(/[^a-z]+/g, " ").replace(/\b(?:[a-z] ){2,}[a-z]\b/g, (run) => run.replaceAll(" ", ""));
    if (crisis.test(letters)) throw new Error("This doesn't belong on a quest list. If you might hurt yourself, talk to someone now. In the US, call or text 988, any time.");
    letters = letters.replace(allowed, " ");
    if (blocked.test(letters) || (username && inUsernames.test(letters))) throw new Error("That isn't allowed here. Use different words.");
  }
}
