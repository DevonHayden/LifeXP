import Icon, { Token } from "./Icon.jsx";
import { plural } from "./format.js";

function Medal({ icon }) {
  return (
    <div className="medal" aria-hidden="true">
      <svg viewBox="0 0 100 110"><path d="M50 3 95 28v54L50 107 5 82V28z" /><path className="inner" d="M50 13 86 33v44L50 97 14 77V33z" /></svg>
      <Icon name={icon} />
    </div>
  );
}

function Payday({ payday, busy, onUse }) {
  const { ready, active_until: until, days_to_next: days } = payday;
  return (
    <div data-tour="payday" className={`payday ${ready || until ? "" : "empty-item"}`}>
      <Token size={84} />
      <div>
        <h3>Payday! <span>×{ready}</span></h3>
        <p>2X XP for 24 hours.</p>
        <p className="hint">{until ? `Active until ${endsAt(until)}.` : `${plural(days, "more day")} of work ${days === 1 ? "earns" : "earn"} the next one.`}</p>
      </div>
      <button className="primary" disabled={busy || !ready || Boolean(until)} onClick={onUse}>{until ? "Active" : "Use Payday!"}</button>
    </div>
  );
}

export const endsAt = (time) => new Date(time).toLocaleString("en-US", { weekday: "short", hour: "numeric", minute: "2-digit" });

export default function Badges({ game, busy, onUsePayday }) {
  const earned = game.badges.filter((badge) => badge.earned).length;
  return (
    <section className="badges">
      <section>
        <h2>Items</h2>
        <Payday payday={game.payday} busy={busy} onUse={onUsePayday} />
      </section>
      <section>
        <h2>Badges</h2>
        <p className="hint">{earned} of {game.badges.length} earned.</p>
        <ul>
          {game.badges.map((badge) => (
            <li key={badge.id} className={badge.earned ? "badge earned" : "badge"}>
              <Medal icon={badge.icon} />
              <h4>{badge.name}</h4>
              <p>{badge.about}</p>
              {badge.unlocks && <p className="unlocks">Unlocks: {badge.unlocks}</p>}
              {badge.earned ? <b>Earned</b> : (
                <div className="toward">
                  <div className="bar" role="progressbar" aria-label={`Progress toward ${badge.name}`} aria-valuemin={0} aria-valuemax={badge.goal} aria-valuenow={badge.progress}><span style={{ width: `${(100 * badge.progress) / badge.goal}%` }} /></div>
                  <small>{badge.progress} / {badge.goal}</small>
                </div>
              )}
            </li>
          ))}
        </ul>
      </section>
    </section>
  );
}
