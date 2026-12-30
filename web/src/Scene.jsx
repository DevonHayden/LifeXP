// The banner art. Each letter in the hero is one pixel.
const HERO = [
  "....hhhhhh....",
  "...hhhhhhhh...",
  "...hssssssh...",
  "...hsessesh...",
  "...hssssssh...",
  "....ssssss....",
  "...rrrrrrrr...",
  "..bjjrjjrjjb..",
  "..bjjjyyjjjb..",
  "..sbjjjjjjbs..",
  "...bjjjjjjb...",
  "....pppppp....",
  "....pp..pp....",
  "....pp..pp....",
  "...www..www...",
];
const COLORS = {
  h: "#2a1748", s: "#e2a27c", e: "#1b1030", r: "#ff5d73", b: "#14827f",
  j: "#1fb5a8", y: "#ffe14a", p: "#2c2f8f", w: "#ffffff",
};
const FAR = [[0, 34], [14, 46], [30, 30], [44, 58], [60, 40], [78, 52], [94, 36], [110, 62], [126, 44], [144, 54], [162, 34], [178, 48], [194, 38], [210, 56], [226, 42]];
const NEAR = [[0, 22], [20, 34], [46, 18], [150, 26], [176, 40], [204, 24], [222, 34]];

export default function Scene() {
  return (
    <svg className="scene" viewBox="0 0 240 110" preserveAspectRatio="xMidYMax slice" shapeRendering="crispEdges" aria-hidden="true">
      <rect width="240" height="110" fill="#5a4fe0" />
      <rect y="34" width="240" height="24" fill="#8f63e6" />
      <rect y="58" width="240" height="22" fill="#e879b9" />
      <rect y="80" width="240" height="30" fill="#ffb199" />
      <rect x="172" y="16" width="22" height="22" fill="#fff3c9" />
      <rect x="168" y="20" width="30" height="14" fill="#fff3c9" />
      {FAR.map(([x, height]) => <rect key={x} x={x} y={98 - height} width="14" height={height} fill="#7a4cc4" />)}
      {NEAR.map(([x, height]) => <rect key={x} x={x} y={98 - height} width="20" height={height} fill="#40279a" />)}
      {NEAR.flatMap(([x, height]) => [4, 12].map((offset) => <rect key={`${x}-${offset}`} x={x + offset} y={104 - height} width="3" height="4" fill="#ffe14a" />))}
      <rect y="96" width="240" height="14" fill="#1c1a6b" />
      <rect y="96" width="240" height="2" fill="#5a4fe0" />
      <g transform="translate(96.2 47) scale(3.4)">
        {HERO.flatMap((row, y) => [...row].map((pixel, x) => COLORS[pixel] && <rect key={`${x}-${y}`} x={x} y={y} width="1.02" height="1.02" fill={COLORS[pixel]} />))}
      </g>
    </svg>
  );
}
