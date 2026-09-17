import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, formatPrice } from "../api/client";
import { PROPERTY_TYPES } from "../constants/site";
import { useAuth } from "../context/AuthContext";

const blank = {
  intent: "buy",
  max_price: "",
  min_bedrooms: 2,
  property_type: "House",
  garden: false,
  parking: false,
  pets: false,
  children: false,
};

export default function Alerts() {
  const { token, user } = useAuth();
  const [form, setForm] = useState(blank);
  const [alerts, setAlerts] = useState([]);
  const [matches, setMatches] = useState([]);
  const [error, setError] = useState("");
  const [ok, setOk] = useState("");

  const load = async () => {
    if (!token) return;
    const data = await api.get("/api/alerts", token);
    setAlerts(data);
  };

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, [token]);

  const submit = async (e) => {
    e.preventDefault();
    if (!user) {
      setError("Please sign in to save property alerts.");
      return;
    }
    setError("");
    setOk("");
    try {
      await api.post(
        "/api/alerts",
        {
          ...form,
          max_price: form.max_price ? Number(form.max_price) : null,
          min_bedrooms: Number(form.min_bedrooms),
        },
        token
      );
      setOk("Alert saved. We will keep matches ready in your dashboard.");
      setForm(blank);
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  const showMatches = async (id) => {
    try {
      const data = await api.get(`/api/alerts/${id}/matches`, token);
      setMatches(data);
    } catch (err) {
      setError(err.message);
    }
  };

  const remove = async (id) => {
    await api.delete(`/api/alerts/${id}`, token);
    setMatches([]);
    await load();
  };

  return (
    <>
      <div className="page-hero">
        <div className="container">
          <h1>Property alerts</h1>
          <p className="page-hero-lead">
            Register your requirements and see matching listings.
          </p>
        </div>
      </div>
      <section className="section">
        <div className="container detail-layout">
          <form className="panel form" onSubmit={submit}>
            <h2>Your requirements</h2>
            {!user && (
              <p className="muted">
                <Link to="/login">Sign in</Link> or <Link to="/register">register</Link> to save alerts.
              </p>
            )}
            {error && <div className="alert">{error}</div>}
            {ok && <div className="alert alert-success">{ok}</div>}
            <div className="form-row two">
              <label className="label">
                Looking to
                <select
                  className="select"
                  value={form.intent}
                  onChange={(e) => setForm({ ...form, intent: e.target.value })}
                >
                  <option value="buy">Buy</option>
                  <option value="rent">Rent</option>
                </select>
              </label>
              <label className="label">
                Max price
                <input
                  className="input"
                  type="number"
                  value={form.max_price}
                  onChange={(e) => setForm({ ...form, max_price: e.target.value })}
                />
              </label>
            </div>
            <div className="form-row two">
              <label className="label">
                Min bedrooms
                <input
                  className="input"
                  type="number"
                  min="0"
                  value={form.min_bedrooms}
                  onChange={(e) => setForm({ ...form, min_bedrooms: e.target.value })}
                />
              </label>
              <label className="label">
                Property type
                <select
                  className="select"
                  value={form.property_type}
                  onChange={(e) => setForm({ ...form, property_type: e.target.value })}
                >
                  {PROPERTY_TYPES.map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </label>
            </div>
            <div className="checkbox-row">
              {[
                ["garden", "Garden"],
                ["parking", "Parking"],
                ["pets", "Pets allowed"],
                ["children", "Suitable for children"],
              ].map(([key, label]) => (
                <label key={key} className="checkbox">
                  <input
                    type="checkbox"
                    checked={form[key]}
                    onChange={(e) => setForm({ ...form, [key]: e.target.checked })}
                  />
                  {label}
                </label>
              ))}
            </div>
            <button className="btn btn-primary" type="submit">
              Save alert
            </button>
          </form>

          <aside className="stack">
            <div className="panel">
              <h3>Your alerts</h3>
              {!user ? (
                <p className="muted">Sign in to manage alerts.</p>
              ) : alerts.length === 0 ? (
                <p className="muted">No alerts yet.</p>
              ) : (
                <div className="stack">
                  {alerts.map((a) => (
                    <div key={a.id} className="alert-item">
                      <strong>
                        {a.intent === "buy" ? "Buy" : "Rent"} · {a.property_type || "Any"} · {a.min_bedrooms}+ beds
                      </strong>
                      <p className="muted" style={{ margin: "0.25rem 0" }}>
                        Max {a.max_price ? formatPrice(a.max_price, a.intent === "rent" ? "rent" : "sale") : "any"}
                      </p>
                      <div className="inline-actions">
                        <button className="btn btn-sm btn-ghost" type="button" onClick={() => showMatches(a.id)}>
                          View matches
                        </button>
                        <button className="btn btn-sm btn-ghost" type="button" onClick={() => remove(a.id)}>
                          Delete
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
            {matches.length > 0 && (
              <div className="panel">
                <h3>Matches</h3>
                <ul>
                  {matches.map((m) => (
                    <li key={m.id}>
                      <Link to={`/properties/${m.reference}`}>
                        {m.title} — {formatPrice(m.price, m.listing_type)}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </aside>
        </div>
      </section>
    </>
  );
}
