import Avatar from "./Avatar.jsx";
import { Coin, Flame } from "./Icon.jsx";

function LevelBar({ player }) {
  return (
    <div className="level">
      <p className="level-number"><span>Level</span> <b>{player.level}</b></p>
      <div className="bar" role="progressbar" aria-label="Progress to next level" aria-valuemin={0} aria-valuemax={player.level_size} aria-valuenow={player.level_xp}>
        <span style={{ width: `${(100 * player.level_xp) / player.level_size}%` }} />
      </div>
      <p className="level-text"><span>{player.level_xp} / {player.level_size} XP</span><span>{player.xp_to_next} XP to level {player.level + 1}</span></p>
    </div>
  );
}

export default function Hero({ player, done, total, busy, onChoose }) {
  return (
    <section className="hero" aria-label="Player">
      <LevelBar player={player} />
      {player.character ? (
        <div className="stage">
          <Avatar character={player.character} top={player.top} />
          <dl>
            <div><dt>Today</dt><dd>{done}<small> / {total}</small></dd></div>
            <div><dt>Best streak</dt><dd><Flame /> {player.best_streak}</dd></div>
            <div><dt>Coins</dt><dd><Coin /> {player.coins}</dd></div>
          </dl>
        </div>
      ) : (
        <div className="choose">
          <h2>Choose your character</h2>
          <p>You can switch in the shop whenever you like.</p>
          <div>
            {[["man", "Male"], ["woman", "Female"]].map(([id, name]) => (
              <button key={id} disabled={busy} onClick={() => onChoose(id, name)}><Avatar character={id} top={player.top} />{name}</button>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
