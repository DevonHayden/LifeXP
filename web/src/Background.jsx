// One picture for each background in the shop. The backgrounds folder draws them.
const PICTURES = import.meta.glob("./backgrounds/*.svg", { eager: true, import: "default", query: "?no-inline" });

export default function Background({ name }) {
  return <img className="background" src={PICTURES[`./backgrounds/${name}.svg`]} alt="" />;
}
