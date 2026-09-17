import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, formatPrice } from "../../api/client";
import {
  APP_STATUSES,
  LEAD_STATUSES,
  MAINT_STATUSES,
  PROPERTY_TYPES,
  VIEWING_STATUSES,
} from "../../constants/site";
import { useAuth } from "../../context/AuthContext";

const blankProperty = {
  title: "",
  property_type: "House",
  listing_type: "sale",
  bedrooms: 3,
  bathrooms: 1,
  price: "",
  address: "",
  postcode: "",
  description: "",
  just_available: true,
  featured: false,
  garden: false,
  parking: false,
  image_url: "",
  approval_status: "approved",
};

export default function AdminDashboard() {
  const { token, user } = useAuth();
  const [users, setUsers] = useState([]);
  const [properties, setProperties] = useState([]);
  const [valuations, setValuations] = useState([]);
  const [mortgages, setMortgages] = useState([]);
  const [contacts, setContacts] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [partners, setPartners] = useState([]);
  const [enquiries, setEnquiries] = useState([]);
  const [viewings, setViewings] = useState([]);
  const [applications, setApplications] = useState([]);
  const [maintenance, setMaintenance] = useState([]);
  const [form, setForm] = useState(blankProperty);
  const [error, setError] = useState("");

  const load = async () => {
    const [u, p, v, m, c, a, partnersList, e, view, apps, maint] = await Promise.all([
      api.get("/api/admin/users", token),
      api.get("/api/properties?status=all", token),
      api.get("/api/valuations", token),
      api.get("/api/mortgage/enquiries", token),
      api.get("/api/contact", token),
      api.get("/api/admin/analytics", token),
      api.get("/api/partner/partners", token),
      api.get("/api/enquiries", token),
      api.get("/api/viewings", token),
      api.get("/api/applications", token),
      api.get("/api/maintenance", token),
    ]);
    setUsers(u);
    setProperties(p);
    setValuations(v);
    setMortgages(m);
    setContacts(c);
    setAnalytics(a);
    setPartners(partnersList);
    setEnquiries(e);
    setViewings(view);
    setApplications(apps);
    setMaintenance(maint);
  };

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, [token]);

  const createProperty = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post(
        "/api/properties",
        {
          ...form,
          price: Number(form.price),
          bedrooms: Number(form.bedrooms),
          bathrooms: Number(form.bathrooms),
        },
        token
      );
      setForm(blankProperty);
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  const setValStatus = async (id, status) => {
    await api.patch(`/api/valuations/${id}`, { status }, token);
    await load();
  };

  const setMortgageStatus = async (id, status) => {
    await api.patch(`/api/mortgage/enquiries/${id}`, { status }, token);
    await load();
  };

  const removeProperty = async (id) => {
    await api.delete(`/api/properties/${id}`, token);
    await load();
  };

  const setApproval = async (id, approval_status, rejection_reason = null) => {
    await api.patch(`/api/properties/${id}/approval`, { approval_status, rejection_reason }, token);
    await load();
  };

  const toggleFeatured = async (p) => {
    await api.put(`/api/properties/${p.id}`, { featured: !p.featured }, token);
    await load();
  };

  const verifyPartner = async (id, partner_status) => {
    await api.patch(`/api/partner/partners/${id}`, { partner_status }, token);
    await load();
  };

  const pending = properties.filter((p) => p.approval_status === "pending_review");

  return (
    <div className="container dashboard">
      <h1>Admin dashboard</h1>
      <p className="muted">Welcome, {user.full_name}</p>
      {error && <div className="alert">{error}</div>}

      {analytics && (
        <div className="dashboard-grid">
          <div className="stat"><span className="muted">Active listings</span><strong>{analytics.active_properties}</strong></div>
          <div className="stat"><span className="muted">Sale / Rent</span><strong>{analytics.sale_count}/{analytics.rent_count}</strong></div>
          <div className="stat"><span className="muted">Pending approvals</span><strong>{analytics.pending_approvals}</strong></div>
          <div className="stat"><span className="muted">Users / Partners</span><strong>{analytics.users}/{analytics.partners}</strong></div>
          <div className="stat"><span className="muted">Enquiries</span><strong>{analytics.enquiries}</strong></div>
          <div className="stat"><span className="muted">Viewings</span><strong>{analytics.viewings}</strong></div>
          <div className="stat"><span className="muted">Applications</span><strong>{analytics.applications}</strong></div>
          <div className="stat"><span className="muted">Open maintenance</span><strong>{analytics.maintenance_open}</strong></div>
        </div>
      )}

      <div className="panel">
        <h3>Pending listing approvals</h3>
        {pending.length === 0 ? (
          <p className="muted">No listings awaiting review.</p>
        ) : (
          <ul className="list-rows">
            {pending.map((p) => (
              <li key={p.id}>
                <div>
                  <Link to={`/properties/${p.reference}`}>{p.title}</Link>
                  <div className="muted">{p.reference} · {formatPrice(p.price, p.listing_type)} · partner #{p.partner_id}</div>
                </div>
                <div style={{ display: "flex", gap: "0.4rem" }}>
                  <button type="button" className="btn btn-sm btn-primary" onClick={() => setApproval(p.id, "approved")}>Approve</button>
                  <button type="button" className="btn btn-sm btn-ghost" onClick={() => setApproval(p.id, "rejected", "Needs more detail / documents")}>Reject</button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="panel">
        <h3>Partner verification</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Name</th><th>Email</th><th>Status</th><th></th></tr>
            </thead>
            <tbody>
              {partners.map((p) => (
                <tr key={p.id}>
                  <td>{p.full_name}</td>
                  <td>{p.email}</td>
                  <td>{p.partner_status}</td>
                  <td>
                    <button type="button" className="btn btn-sm btn-ghost" onClick={() => verifyPartner(p.id, "verified")}>Verify</button>
                    <button type="button" className="btn btn-sm btn-ghost" onClick={() => verifyPartner(p.id, "rejected")}>Reject</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="panel">
        <h3>Users</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Name</th><th>Email</th><th>Role</th></tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td>{u.full_name}</td>
                  <td>{u.email}</td>
                  <td>{u.role}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="panel">
        <h3>Add property</h3>
        <form className="form" onSubmit={createProperty}>
          <div className="form-row two">
            <label className="label">Title<input className="input" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></label>
            <label className="label">Address<input className="input" required value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} /></label>
          </div>
          <div className="form-row two">
            <label className="label">Type
              <select className="select" value={form.property_type} onChange={(e) => setForm({ ...form, property_type: e.target.value })}>
                {PROPERTY_TYPES.filter((t) => !["All", "Residential"].includes(t)).map((t) => <option key={t}>{t}</option>)}
              </select>
            </label>
            <label className="label">Listing
              <select className="select" value={form.listing_type} onChange={(e) => setForm({ ...form, listing_type: e.target.value })}>
                <option value="sale">Sale</option>
                <option value="rent">Rent</option>
              </select>
            </label>
          </div>
          <div className="form-row two">
            <label className="label">Price<input className="input" type="number" required value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} /></label>
            <label className="label">Bedrooms<input className="input" type="number" value={form.bedrooms} onChange={(e) => setForm({ ...form, bedrooms: e.target.value })} /></label>
          </div>
          <label className="label">Description<textarea className="textarea" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></label>
          <label className="checkbox"><input type="checkbox" checked={form.featured} onChange={(e) => setForm({ ...form, featured: e.target.checked })} /> Featured</label>
          <button className="btn btn-primary" type="submit">Create listing</button>
        </form>
      </div>

      <div className="panel">
        <h3>Listings</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Ref</th><th>Title</th><th>Price</th><th>Approval</th><th></th></tr>
            </thead>
            <tbody>
              {properties.map((p) => (
                <tr key={p.id}>
                  <td>{p.reference}</td>
                  <td>{p.title}</td>
                  <td>{formatPrice(p.price, p.listing_type)}</td>
                  <td>{p.approval_status}</td>
                  <td style={{ whiteSpace: "nowrap" }}>
                    <button className="btn btn-sm btn-ghost" type="button" onClick={() => toggleFeatured(p)}>
                      {p.featured ? "Unfeature" : "Feature"}
                    </button>
                    <button className="btn btn-sm btn-ghost" type="button" onClick={() => removeProperty(p.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <WorkflowTables
        enquiries={enquiries}
        viewings={viewings}
        applications={applications}
        maintenance={maintenance}
        token={token}
        onReload={load}
      />

      <EnquiryTables
        valuations={valuations}
        mortgages={mortgages}
        contacts={contacts}
        onValStatus={setValStatus}
        onMortgageStatus={setMortgageStatus}
      />
    </div>
  );
}

function WorkflowTables({ enquiries, viewings, applications, maintenance, token, onReload }) {
  return (
    <>
      <div className="panel">
        <h3>Property enquiries</h3>
        <ul className="list-rows">
          {enquiries.map((e) => (
            <li key={e.id}>
              <div>
                {e.full_name} · {e.property?.reference}
                <div className="muted">{e.message}</div>
              </div>
              <select
                className="select"
                style={{ width: "auto" }}
                value={e.status}
                onChange={async (ev) => {
                  await api.patch(`/api/enquiries/${e.id}`, { status: ev.target.value }, token);
                  await onReload();
                }}
              >
                {LEAD_STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </li>
          ))}
        </ul>
      </div>
      <div className="panel">
        <h3>Viewings</h3>
        <ul className="list-rows">
          {viewings.map((v) => (
            <li key={v.id}>
              <div>
                {v.property?.reference} · {new Date(v.preferred_at).toLocaleString()}
              </div>
              <select
                className="select"
                style={{ width: "auto" }}
                value={v.status}
                onChange={async (ev) => {
                  await api.patch(`/api/viewings/${v.id}`, { status: ev.target.value }, token);
                  await onReload();
                }}
              >
                {VIEWING_STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </li>
          ))}
        </ul>
      </div>
      <div className="panel">
        <h3>Rental applications</h3>
        <ul className="list-rows">
          {applications.map((a) => (
            <li key={a.id}>
              <div>{a.property?.reference} · household {a.household_size}</div>
              <select
                className="select"
                style={{ width: "auto" }}
                value={a.status}
                onChange={async (ev) => {
                  await api.patch(`/api/applications/${a.id}`, { status: ev.target.value }, token);
                  await onReload();
                }}
              >
                {APP_STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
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
                onChange={async (ev) => {
                  await api.patch(`/api/maintenance/${t.id}`, { status: ev.target.value }, token);
                  await onReload();
                }}
              >
                {MAINT_STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </li>
          ))}
        </ul>
      </div>
    </>
  );
}

export function EnquiryTables({ valuations, mortgages, contacts, onValStatus, onMortgageStatus }) {
  return (
    <>
      <div className="panel">
        <h3>Valuation requests</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Type</th><th>Name</th><th>Address</th><th>Status</th><th></th></tr>
            </thead>
            <tbody>
              {valuations.map((v) => (
                <tr key={v.id}>
                  <td>{v.valuation_type}</td>
                  <td>{v.full_name}</td>
                  <td>{v.property_address}</td>
                  <td>{v.status}</td>
                  <td>
                    <button className="btn btn-sm btn-ghost" type="button" onClick={() => onValStatus(v.id, "contacted")}>Mark contacted</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <div className="panel">
        <h3>Mortgage enquiries</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Name</th><th>Email</th><th>Price</th><th>Status</th><th></th></tr>
            </thead>
            <tbody>
              {mortgages.map((m) => (
                <tr key={m.id}>
                  <td>{m.full_name}</td>
                  <td>{m.email}</td>
                  <td>{m.property_price ? formatPrice(m.property_price, "sale") : "—"}</td>
                  <td>{m.status}</td>
                  <td>
                    <button className="btn btn-sm btn-ghost" type="button" onClick={() => onMortgageStatus(m.id, "handled")}>Mark handled</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      {contacts && (
        <div className="panel">
          <h3>Contact messages</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Name</th><th>Subject</th><th>Message</th><th>Status</th></tr>
              </thead>
              <tbody>
                {contacts.map((c) => (
                  <tr key={c.id}>
                    <td>{c.full_name}</td>
                    <td>{c.subject || "—"}</td>
                    <td>{c.message.slice(0, 80)}</td>
                    <td>{c.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}
