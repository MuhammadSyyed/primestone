import { NavLink, Link } from "react-router-dom";
import { useEffect, useState } from "react";
import BrandLogo from "./BrandLogo";
import { useAuth } from "../context/AuthContext";

const links = [
  { to: "/properties", label: "Properties" },
  { to: "/valuations", label: "Valuations" },
  { to: "/selling", label: "Selling" },
  { to: "/alerts", label: "Property Alerts" },
  { to: "/contact", label: "Contact" },
];

export default function Header() {
  const { user, logout, dashboardPath } = useAuth();
  const [open, setOpen] = useState(false);

  useEffect(() => {
    document.body.classList.toggle("nav-open", open);
    return () => document.body.classList.remove("nav-open");
  }, [open]);

  useEffect(() => {
    if (!open) return undefined;
    const onKey = (e) => {
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  const close = () => setOpen(false);

  return (
    <header className="site-header">
      <div className="container header-inner">
        <Link to="/" className="brand" onClick={close} aria-label="PrimeStone Property Solutions home">
          <BrandLogo variant="header" />
        </Link>

        <button
          className="menu-toggle"
          type="button"
          aria-label={open ? "Close menu" : "Open menu"}
          aria-expanded={open}
          aria-controls="site-nav"
          onClick={() => setOpen((v) => !v)}
        >
          {open ? "Close" : "Menu"}
        </button>

        {open && <button type="button" className="nav-backdrop" aria-label="Close menu" onClick={close} />}

        <nav id="site-nav" className={`nav ${open ? "open" : ""}`} aria-label="Main">
          {links.map((l) => (
            <NavLink key={l.to} to={l.to} onClick={close}>
              {l.label}
            </NavLink>
          ))}
          {user ? (
            <>
              <NavLink to={dashboardPath} onClick={close}>
                Dashboard
              </NavLink>
              <button
                type="button"
                className="btn btn-outline-inverse nav-cta"
                onClick={() => {
                  logout();
                  close();
                }}
              >
                Sign out
              </button>
            </>
          ) : (
            <Link to="/login" className="btn btn-accent nav-cta" onClick={close}>
              Sign in
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
