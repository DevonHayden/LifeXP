const PATHS = {
  home: "M4 11 12 4l8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z",
  shop: "M5 8h14l-1 12H6zM9 8V7a3 3 0 0 1 6 0v1",
  friends: "M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6M16 4.4a3.5 3.5 0 0 1 0 6.2M18 14.5c2.2.8 3.5 2.8 3.5 5.5",
  guide: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9.5 9.3a2.6 2.6 0 1 1 3.7 2.4c-.8.4-1.2 1-1.2 1.9M12 16.8h.01",
  more: "M5 12h.01M12 12h.01M19 12h.01",
  down: "m6 9 6 6 6-6",
  badges: "M8 4h8v5a4 4 0 0 1-8 0zM8 5H4.5v1.500A3.500 3.500 0 0 0 8 10M16 5h3.500v1.500A3.500 3.500 0 0 1 16 10M12 13v4M8.500 20h7M9.500 20c0-1.700 1-3 2.500-3s2.500 1.300 2.500 3",
  work: "M4 8h16v11H4zM9 8V5h6v3M4 13h16M12 12v2",
  check: "m5 12.500 4.500 4.500L19 7.500",
  flame: "M13 3c.5 3-1 4.700-2.600 6.300C8.800 11 7 12.700 7 15.500a5.500 5.500 0 0 0 11 0c0-2.500-1.200-4.200-2.400-5.800-.4 1.300-.9 2-1.800 2.600C14.500 9 15 5.600 13 3z",
  star: "m12 3.500 2.600 5.400 5.900.8-4.300 4.100 1.100 5.900L12 16.800l-5.300 2.900 1.100-5.900L3.500 9.700l5.900-.8z",
  school: "M2.500 9 12 5l9.500 4L12 13zM6.500 11v5c3 2.500 8 2.500 11 0v-5M21.500 9v5",
  book: "M12 6.500C10 5 7 4.500 4 5v13c3-.5 6 0 8 1.500 2-1.500 5-2 8-1.500V5c-3-.5-6 0-8 1.500zM12 6.500v13",
  gym: "M3 10v4M6 7v10M18 7v10M21 10v4M6 12h12",
  coin: "M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM12 8v8M9.500 10h4M10.500 14h4",
  scenery: "M4 5h16v14H4zM4 16l4.500-5 4 4.500 2.500-2.500 5 5M15.500 9.500h.01",
  plus: "M12 5v14M5 12h14",
};

export default function Icon({ name }) {
  return (
    <svg className={`icon icon-${name}`} viewBox="0 0 24 24" aria-hidden="true">
      <path d={PATHS[name]} />
    </svg>
  );
}

export function Flame() {
  return (
    <svg className="flame" viewBox="0 0 24 24" aria-hidden="true">
      <path d="M13 2c.6 3.4-1.2 5.2-2.9 7C8.3 10.9 6 12.900 6 16a6.5 6.5 0 0 0 12.9.6c.2-3-1.1-5-2.5-6.9-.4 1.500-1 2.400-2 3C14.8 8.9 15.4 5 13 2z" />
      <path className="core" d="M12.300 13c.2 1.700-2.300 2.500-2.300 5a2.700 2.700 0 0 0 5.400.2c.1-2.100-1.500-3.200-3.100-5.200z" />
    </svg>
  );
}

/** The 2X token: a gold disc with a notched rim. `size` is its height in pixels. */
export function Token({ size = 28 }) {
  return (
    <svg className="token" viewBox="0 0 100 100" style={{ height: size, width: size }} role="img" aria-label="2X XP">
      <circle cx="50" cy="50" r="47" fill="#8a5a00" />
      <circle cx="50" cy="50" r="42" fill="none" stroke="#ffd45c" strokeWidth="10" strokeDasharray="9 4.200" />
      <circle cx="50" cy="50" r="35" fill="#15181f" stroke="#fff0b8" strokeWidth="3" />
      <text x="48" y="57" textAnchor="middle" className="token-2x">2X</text>
      <text x="50" y="74" textAnchor="middle" className="token-xp">XP</text>
    </svg>
  );
}

export const Coin = () => <span className="coin" aria-hidden="true" />;
