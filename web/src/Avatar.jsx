// One picture for each character and shirt. The avatars folder draws them.
const PICTURES = import.meta.glob("./avatars/*.webp", { eager: true, import: "default" });
const NAMES = { man: "Male character", woman: "Female character", wolf: "Wolf" };

export default function Avatar({ character, top }) {
  const file = character === "wolf" ? "wolf" : `${character}-${top}`;
  return <img className={`avatar avatar-${character}`} src={PICTURES[`./avatars/${file}.webp`]} alt={NAMES[character]} />;
}
