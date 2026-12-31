// The rating is a number from 1 to 5. Ranks and stars are two ways to show it.
export const VIEWS = ["Ranks", "Stars"];

export default function Rating({ rating, rank, view }) {
  if (view === "Ranks") return <b className={`rank rank-${rank}`} role="img" aria-label={`Rank ${rank}`}>{rank}</b>;
  return (
    <span className="stars" role="img" aria-label={`${rating} out of 5 stars`}>
      {"★".repeat(rating)}<i>{"★".repeat(5 - rating)}</i>
    </span>
  );
}
