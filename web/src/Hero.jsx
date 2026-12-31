import Avatar from "./Avatar.jsx";
import { endsAt } from "./Badges.jsx";
import { Coin, Flame } from "./Icon.jsx";

function LevelBar({ player }) {
  return (
    <div className="level" data-tour="level">
      <p className="level-number"><span>Level</span> <b>{player.level}</b></p>
      <div className="bar" role="progressbar" aria-label="Progress to next level" aria-valuemin={0} aria-valuemax={player.level_size} aria-valuenow={player.level_xp}>
        <span style={{ width: `${(100 * player.level_xp) / player.level_size}%` }} />
      </div>
      <p className="level-text"><span>{player.level_xp} / {player.level_size} XP</span><span>{player.xp_to_next} XP to level {player.level + 1}</span></p>
    </div>
  );
}

export default function Hero({ player, doubleUntil, done, total }) {
  return (
    <section className="hero" aria-label="Player">
      {player.username && <p className="username">{player.username}</p>}
      <LevelBar player={player} />
      {doubleUntil && <p className="double">Double XP until {endsAt(doubleUntil)}</p>}
      <div className="stage" data-tour="character">
        <Avatar character={player.character} top={player.top} />
        <dl>
          <div><dt>Today</dt><dd>{done}<small> / {total}</small></dd></div>
          <div><dt>Best streak</dt><dd><Flame /> {player.best_streak}</dd></div>
          <div><dt>Coins</dt><dd><Coin /> {player.coins}</dd></div>
        </dl>
      </div>
    </section>
  );
}
