const PATHS = {
  home: "M4 11 12 4l8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z",
  shop: "M5 8h14l-1 12H6zM9 8V7a3 3 0 0 1 6 0v1",
  friends: "M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6M16 4.4a3.5 3.5 0 0 1 0 6.2M18 14.5c2.2.8 3.5 2.8 3.5 5.5",
  guide: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9.5 9.3a2.6 2.6 0 1 1 3.7 2.4c-.8.4-1.2 1-1.2 1.9M12 16.8h.01",
  more: "M5 12h.01M12 12h.01M19 12h.01",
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

export const Coin = () => <span className="coin" aria-hidden="true" />;
