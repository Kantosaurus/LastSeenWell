"use client";

import { Moon, Sun } from "@phosphor-icons/react/ssr";

/** Flips html[data-theme] and remembers the choice. The icon swaps in CSS, so there is no state to hydrate. */
export function ThemeToggle() {
  function toggle() {
    const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("theme", next);
  }
  return (
    <button type="button" onClick={toggle} aria-label="Switch between light and dark mode" title="Light or dark mode" className="theme grid size-9 place-items-center">
      <Sun size={20} className="light:hidden" />
      <Moon size={20} className="hidden light:block" />
    </button>
  );
}
