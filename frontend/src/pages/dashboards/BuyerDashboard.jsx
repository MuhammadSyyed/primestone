import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, formatPrice } from "../../api/client";
import { useAuth } from "../../context/AuthContext";

const TABS = [
  { id: "overview", label: "Overview" },
  { id: "saved", label: "Saved" },
  { id: "searches", label: "Searches" },
  { id: "viewings", label: "Viewings" },
  { id: "enquiries", label: "Enquiries" },
  { id: "applications", label: "Applications" },
  { id: "tenancy", label: "Tenancy" },
  { id: "notifications", label: "Notifications" },
];

export default function BuyerDashboard() {
  const { token, user, refreshUser } = useAuth();
  const [tab, setTab] = useState("overview");
  const [alerts, setAlerts] = useState([]);
  const [favourites, setFavourites] = useState([]);
  const [searches, setSearches] = useState([]);
  const [viewings, setViewings] = useState([]);
  const [enquiries, setEnquiries] = useState([]);
  const [applications, setApplications] = useState([]);
  const [tenancies, setTenancies] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [maintenance, setMaintenance] = useState({ property_id: "", category: "general", description: "" });
  const [profile, setProfile] = useState({ full_name: "", phone: "" });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const load = async () => {
    const [a, f, s, v, e, apps, t, n] = await Promise.all([
      api.get("/api/alerts", token),
      api.get("/api/favourites", token),
      api.get("/api/saved-searches", token),
      api.get("/api/viewings/mine", token),
      api.get("/api/enquiries/mine", token),
      api.get("/api/applications/mine", token),
      api.get("/api/tenancies/mine", token),
      api.get("/api/notifications", token),
    ]);
    setAlerts(a);
    setFavourites(f);
    setSearches(s);
    setViewings(v);
    setEnquiries(e);
    setApplications(apps);
    setTenancies(t);
    setNotifications(n);
    if (t[0]) setMaintenance((m) => ({ ...m, property_id: String(t[0].property_id) }));
  };

  useEffect(() => {
    setProfile({ full_name: user?.full_name || "", phone: user?.phone || "" });
    load().catch((err) => setError(err.message));
  }, [token, user]);

  const removeFav = async (propertyId) => {
    await api.delete(`/api/favourites/${propertyId}`, token);
    await load();
  };

  const reportMaintenance = async (e) => {
    e.preventDefault();
    try {
      await api.post(
        "/api/maintenance",
        {
          property_id: Number(maintenance.property_id),
          category: maintenance.category,
          description: maintenance.description,
          photos: [],
        },
        token
      );
      setMessage("Maintenance issue reported.");
      setMaintenance((m) => ({ ...m, description: "" }));
    } catch (err) {
      setError(err.message);
    }
  };

  const saveProfile = async (e) => {
    e.preventDefault();
    try {
      await api.put("/api/auth/me", profile, token);
      await refreshUser();
      setMessage("Profile updated.");
    } catch (err) {
      setError(err.message);
    }
  };

  const markAllRead = async () => {
    await api.post("/api/notifications/read-all", {}, token);
    await load();
  };

  return (
    <div className="container dashboard">
      <h1>Customer dashboard</h1>
      <p className="muted">Welcome, {user.full_name}</p>
      {error && <div className="alert">{error}</div>}
      {message && <div className="alert alert-success">{message}</div>}

      <div className="tabs" role="tablist" aria-label="Dashboard sections">
        {TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            role="tab"
            aria-selected={tab === t.id}
            className={`tab ${tab === t.id ? "active" : ""}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {tab === "overview" && (
        <>
          <div className="dashboard-grid">
            <div className="stat"><span className="muted">Saved</span><strong>{favourites.length}</strong></div>
            <div className="stat"><span className="muted">Searches</span><strong>{searches.length}</strong></div>
            <div className="stat"><span className="muted">Viewings</span><strong>{viewings.length}</strong></div>
            <div className="stat"><span className="muted">Enquiries</span><strong>{enquiries.length}</strong></div>
            <div className="stat"><span className="muted">Applications</span><strong>{applications.length}</strong></div>
            <div className="stat"><span className="muted">Alerts</span><strong>{alerts.length}</strong></div>
          </div>
          <div className="panel">
            <h3>Status pipeline</h3>
            <p className="muted">Enquiry → Contacted → Viewing → Application → Completed</p>
            <div className="pipeline">
              {["new", "contacted", "viewing", "application", "completed"].map((s) => (
                <span key={s} className="status-pill">
                  {s}: {enquiries.filter((e) => e.status === s).length}
                </span>
              ))}
            </div>
          </div>
          <div className="panel">
            <h3>Profile</h3>
            <form className="form" onSubmit={saveProfile}>
              <label className="label">Full name<input className="input" value={profile.full_name} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} /></label>
              <label className="label">Phone<input className="input" value={profile.phone} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} /></label>
              <button className="btn btn-primary" type="submit">Save profile</button>
            </form>
          </div>
        </>
      )}

      {tab === "saved" && (
        <div className="panel">
          <h3>Saved properties</h3>
          {favourites.length === 0 ? (
            <p className="muted">None yet. <Link to="/properties">Browse properties</Link>.</p>
          ) : (
            <ul className="list-rows">
              {favourites.map((f) => (
                <li key={f.id}>
                  <div>
                    <Link to={`/properties/${f.property?.reference}`}>{f.property?.title}</Link>
                    <div className="muted">{f.property ? formatPrice(f.property.price, f.property.listing_type) : ""}</div>
                  </div>
                  <button type="button" className="btn btn-ghost btn-sm" onClick={() => removeFav(f.property_id)}>Remove</button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {tab === "searches" && (
        <div className="panel">
          <h3>Saved searches & alerts</h3>
          <p className="muted"><Link to="/properties">Create from search</Link> or <Link to="/alerts">classic alerts</Link>.</p>
          <ul className="list-rows">
            {searches.length === 0 && alerts.length === 0 ? (
              <li className="muted" style={{ border: "none" }}>No saved searches yet.</li>
            ) : null}
            {searches.map((s) => {
              const f = s.filters || {};
              const bits = [
                f.listing_type === "rent" ? "Rent" : f.listing_type === "sale" ? "Buy" : null,
                f.postcode || f.town || null,
                f.min_beds ? `${f.min_beds}+ beds` : null,
                f.max_price ? `up to £${Number(f.max_price).toLocaleString()}` : null,
                f.property_type && f.property_type !== "All" ? f.property_type : null,
              ].filter(Boolean);
              return (
                <li key={s.id}>
                  <div>
                    <strong>{s.name}</strong>
                    <div className="muted">
                      {bits.length ? bits.join(" · ") : "Custom filters"}
                      {s.alert_enabled ? " · Alerts on" : ""}
                    </div>
                  </div>
                </li>
              );
            })}
            {alerts.map((a) => (
              <li key={`a-${a.id}`}>
                <div>
                  <strong>Alert</strong>
                  <div className="muted">
                    {a.intent === "buy" ? "Buy" : "Rent"} · max {a.max_price || "any"} · {a.min_bedrooms}+ beds
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {tab === "viewings" && (
        <div className="panel">
          <h3>Viewing requests</h3>
          <ul className="list-rows">
            {viewings.map((v) => (
              <li key={v.id}>
                <div>
                  <Link to={`/properties/${v.property?.reference}`}>{v.property?.title || v.property_id}</Link>
                  <div className="muted">{new Date(v.preferred_at).toLocaleString()} · {v.status}</div>
                </div>
                <span className="status-pill">{v.status}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {tab === "enquiries" && (
        <div className="panel">
          <h3>Enquiries</h3>
          <ul className="list-rows">
            {enquiries.map((e) => (
              <li key={e.id}>
                <div>
                  <Link to={`/properties/${e.property?.reference}`}>{e.property?.title}</Link>
                  <div className="muted">{e.message}</div>
                </div>
                <span className="status-pill">{e.status}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {tab === "applications" && (
        <div className="panel">
          <h3>Rental applications</h3>
          <ul className="list-rows">
            {applications.map((a) => (
              <li key={a.id}>
                <div>
                  <Link to={`/properties/${a.property?.reference}`}>{a.property?.title}</Link>
                  <div className="muted">{a.notes || "—"}</div>
                </div>
                <span className="status-pill">{a.status}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {tab === "tenancy" && (
        <>
          <div className="panel">
            <h3>Your tenancies</h3>
            {tenancies.length === 0 ? (
              <p className="muted">No active tenancy records.</p>
            ) : (
              <ul>
                {tenancies.map((t) => (
                  <li key={t.id}>
                    <Link to={`/properties/${t.property?.reference}`}>{t.property?.title}</Link>
                    {" "}— £{t.rent} pcm · deposit £{t.deposit} · {t.status}
                    <div className="muted">{t.start_date} → {t.end_date || "open"}</div>
                  </li>
                ))}
              </ul>
            )}
          </div>
          {tenancies.length > 0 && (
            <div className="panel">
              <h3>Report maintenance</h3>
              <form className="form" onSubmit={reportMaintenance}>
                <label className="label">
                  Property
                  <select className="select" value={maintenance.property_id} onChange={(e) => setMaintenance({ ...maintenance, property_id: e.target.value })}>
                    {tenancies.map((t) => (
                      <option key={t.id} value={t.property_id}>{t.property?.title || t.property_id}</option>
                    ))}
                  </select>
                </label>
                <label className="label">Category<input className="input" value={maintenance.category} onChange={(e) => setMaintenance({ ...maintenance, category: e.target.value })} /></label>
                <label className="label">Description<textarea className="textarea" required value={maintenance.description} onChange={(e) => setMaintenance({ ...maintenance, description: e.target.value })} /></label>
                <button className="btn btn-primary" type="submit">Submit</button>
              </form>
            </div>
          )}
        </>
      )}

      {tab === "notifications" && (
        <div className="panel">
          <div style={{ display: "flex", justifyContent: "space-between", gap: "1rem", alignItems: "center" }}>
            <h3>Notifications</h3>
            <button type="button" className="btn btn-ghost btn-sm" onClick={markAllRead}>Mark all read</button>
          </div>
          <ul>
            {notifications.map((n) => (
              <li key={n.id} className={n.read ? "muted" : ""}>
                <strong>{n.title}</strong> — {n.body}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
