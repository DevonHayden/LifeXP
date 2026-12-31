// The rating is a number from 1 to 5. Stars and ranks are two ways to show it.
export const VIEWS = ["Stars", "Ranks", "Both"];

export default function Rating({ rating, rank, view }) {
  return (
    <span className="rating">
      {view !== "Stars" && <b className={`rank rank-${rank}`} role="img" aria-label={`Rank ${rank}`}>{rank}</b>}
      {view !== "Ranks" && (
        <span role="img" aria-label={`${rating} out of 5 stars`}>
          {"★".repeat(rating)}<i>{"★".repeat(5 - rating)}</i>
        </span>
      )}
    </span>
  );
}
