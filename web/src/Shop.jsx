import Avatar from "./Avatar.jsx";
import Background from "./Background.jsx";
import { Coin } from "./Icon.jsx";

const SECTIONS = [["character", "Characters"], ["top", "Shirts"], ["background", "Backgrounds"]];

function Picture({ item, player }) {
  if (item.kind === "background") return <Background name={item.id} />;
  const character = item.kind === "character" ? item.id : player.character === "wolf" ? "man" : player.character;
  return <Avatar character={character} top={item.kind === "top" ? item.id : player.top} />;
}

function Item({ item, player, busy, onBuy, onUse }) {
  const missing = item.price - player.coins;
  return (
    <li className={`item item-${item.kind}`} data-tour={item.id}>
      <div className="picture"><Picture item={item} player={player} /></div>
      <h4>{item.name}</h4>
      <p>{item.price ? <><Coin /> {item.price}</> : "Free"}</p>
      {item.in_use ? <button disabled>In use</button>
        : item.owned ? <button disabled={busy} onClick={() => onUse(item)} aria-label={`Use ${item.name}`}>Use</button>
        : missing > 0 ? <button disabled>Need {missing} more</button>
        : <button className="primary" disabled={busy} onClick={() => onBuy(item)} aria-label={`Buy ${item.name}`}>Buy</button>}
    </li>
  );
}

export default function Shop({ game, ...actions }) {
  return (
    <section className="shop">
      {SECTIONS.map(([kind, title]) => {
        const items = game.shop.filter((item) => item.kind === kind);
        return (
          <section key={kind} id={`${kind}s`}>
            <h2>{title}</h2>
            {kind === "top" && game.player.character === "wolf" && <p>The wolf does not wear shirts. They return when you switch back.</p>}
            {[...new Set(items.map((item) => item.group))].map((group) => (
              <div key={group ?? kind}>
                {group && <h3>{group}</h3>}
                <ul>{items.filter((item) => item.group === group).map((item) => <Item key={item.id} item={item} player={game.player} {...actions} />)}</ul>
              </div>
            ))}
          </section>
        );
      })}
    </section>
  );
}
