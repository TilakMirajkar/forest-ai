import { NavLink } from "react-router-dom";

const tabs = [
  { to: "/write", label: "Write" },
  { to: "/entries", label: "Pages" },
  { to: "/week", label: "Week" },
  { to: "/garden", label: "Garden" },
];

export function BottomNav() {
  return (
    <nav className="fixed inset-x-0 bottom-0 border-t border-gold/30 bg-parchment/95 pb-[env(safe-area-inset-bottom)] backdrop-blur">
      <ul className="mx-auto flex max-w-md justify-around">
        {tabs.map((t) => (
          <li key={t.to}>
            <NavLink
              to={t.to}
              className={({ isActive }) =>
                `block px-4 py-3 text-sm transition ${
                  isActive ? "font-medium text-forest" : "opacity-50"
                }`
              }
            >
              {t.label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  );
}