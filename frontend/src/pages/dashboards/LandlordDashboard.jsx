import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, formatPrice } from "../../api/client";
import { MAINT_STATUSES } from "../../constants/site";
import { useAuth } from "../../context/AuthContext";

export default function LandlordDashboard() {
  const { token, user } = useAuth();
  const [valuations, setValuations] = useState([]);
  const [properties, setProperties] = useState([]);
  const [tenancies, setTenancies] = useState([]);
  const [applications, setApplications] = useState([]);
  const [maintenance, setMaintenance] = useState([]);
  const [error, setError] = useState("");

  const load = async () => {
    const [v, props, t, apps, m] = await Promise.all([
      api.get("/api/valuations/mine", token),
      api.get(`/api/properties?status=all&owner_id=${user.id}`, token),
      api.get("/api/tenancies/mine", token),
      api.get("/api/applications", token),
      api.get("/api/maintenance/mine", token),
    ]);
    setValuations(v);
    setProperties(props);
    setTenancies(t);
    setApplications(apps);
    setMaintenance(m);
  };

  useEffect(() => {
    if (user?.id) load().catch((e) => setError(e.message));
  }, [token, user]);

  const income = tenancies
    .filter((t) => t.status === "active")
    .reduce((sum, t) => sum + (t.rent || 0), 0);

  return (
    <div className="container dashboard">
      <h1>Landlord dashboard</h1>
      <p className="muted">Welcome, {user.full_name}</p>
      {error && <div className="alert">{error}</div>}

      <div className="dashboard-grid">
        <div className="stat"><span className="muted">Properties</span><strong>{properties.length}</strong></div>
        <div className="stat"><span className="muted">Active tenancies</span><strong>{tenancies.filter((t) => t.status === "active").length}</strong></div>
        <div className="stat"><span className="muted">Monthly rent</span><strong>£{income.toLocaleString()}</strong></div>
        <div className="stat"><span className="muted">Maintenance open</span><strong>{maintenance.filter((m) => m.status !== "completed").length}</strong></div>
        <div className="stat"><span className="muted">Applications</span><strong>{applications.length}</strong></div>
        <div className="stat"><span className="muted">Valuations</span><strong>{valuations.length}</strong></div>
      </div>

      <div className="panel">
        <h3>Your properties</h3>
        {properties.length === 0 ? (
          <p className="muted">No owned listings linked yet. Contact an agent to link your properties, or book a valuation.</p>
        ) : (
          <ul className="list-rows">
            {properties.map((p) => (
              <li key={p.id}>
                <div>
                  <Link to={`/properties/${p.reference}`}>{p.title}</Link>
                  <div className="muted">{formatPrice(p.price, p.listing_type)} · {p.approval_status}</div>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="panel">
        <h3>Tenants & tenancies</h3>
        <ul>
          {tenancies.map((t) => (
            <li key={t.id}>
              <Link to={`/properties/${t.property?.reference}`}>{t.property?.title}</Link>
              {" "}— tenant #{t.tenant_id} · £{t.rent} pcm · deposit £{t.deposit} · {t.status}
            </li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Rental applications</h3>
        <ul className="list-rows">
          {applications.map((a) => (
            <li key={a.id}>
              <div>{a.property?.title} · household {a.household_size}</div>
              <span className="status-pill">{a.status}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Maintenance</h3>
        <ul className="list-rows">
          {maintenance.map((t) => (
            <li key={t.id}>
              <div>
                {t.property?.reference} · {t.category}
                <div className="muted">{t.description}</div>
              </div>
              <select
                className="select"
                style={{ width: "auto" }}
                value={t.status}
                onChange={async (e) => {
                  await api.patch(`/api/maintenance/${t.id}`, { status: e.target.value }, token);
                  await load();
                }}
              >
                {MAINT_STATUSES.map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Statements</h3>
        <p className="muted">
          Rental income summary (active tenancies): <strong>£{income.toLocaleString()} pcm</strong>.
          Full accounting statements can be attached in Phase 4 monetisation workflows.
        </p>
      </div>

      <div className="panel">
        <h3>Your valuation requests</h3>
        {valuations.length === 0 ? (
          <p className="muted">
            No requests yet. <Link to="/valuations">Book a free valuation</Link>.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Type</th>
                  <th>Address</th>
                  <th>Expected</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {valuations.map((v) => (
                  <tr key={v.id}>
                    <td>{v.valuation_type}</td>
                    <td>{v.property_address}</td>
                    <td>
                      {v.expected_price
                        ? formatPrice(v.expected_price, v.valuation_type === "lettings" ? "rent" : "sale")
                        : "—"}
                    </td>
                    <td>{v.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <div style={{ marginTop: "1rem", display: "flex", gap: "0.75rem", flexWrap: "wrap" }}>
          <Link to="/valuations" className="btn btn-primary btn-sm">New valuation</Link>
          <Link to="/selling" className="btn btn-outline btn-sm">Selling guide</Link>
        </div>
      </div>
    </div>
  );
}
