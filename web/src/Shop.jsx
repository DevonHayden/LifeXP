import Avatar from "./Avatar.jsx";
import { Coin } from "./Icon.jsx";

const SECTIONS = [["character", "Characters"], ["top", "Shirts"]];

function Item({ item, player, busy, onBuy, onUse }) {
  const character = item.kind === "character" ? item.id : player.character === "wolf" || !player.character ? "man" : player.character;
  const missing = item.price - player.coins;
  return (
    <li className={`item item-${item.kind}`}>
      <div className="picture"><Avatar character={character} top={item.kind === "top" ? item.id : player.top} /></div>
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
      {SECTIONS.map(([kind, title]) => (
        <section key={kind}>
          <h2>{title}</h2>
          {kind === "top" && game.player.character === "wolf" && <p>The wolf doesn't wear shirts. They'll show when you switch back.</p>}
          <ul>{game.shop.filter((item) => item.kind === kind).map((item) => <Item key={item.id} item={item} player={game.player} {...actions} />)}</ul>
        </section>
      ))}
    </section>
  );
}
