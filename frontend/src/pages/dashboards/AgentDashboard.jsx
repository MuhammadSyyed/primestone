import { useEffect, useState } from "react";
import { api, formatPrice } from "../../api/client";
import { LEAD_STATUSES, PROPERTY_TYPES, VIEWING_STATUSES } from "../../constants/site";
import { useAuth } from "../../context/AuthContext";
import { EnquiryTables } from "./AdminDashboard";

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
  garden: false,
  parking: false,
};

export default function AgentDashboard() {
  const { token, user } = useAuth();
  const [properties, setProperties] = useState([]);
  const [valuations, setValuations] = useState([]);
  const [mortgages, setMortgages] = useState([]);
  const [enquiries, setEnquiries] = useState([]);
  const [viewings, setViewings] = useState([]);
  const [form, setForm] = useState(blankProperty);
  const [error, setError] = useState("");

  const load = async () => {
    const [p, v, m, e, view] = await Promise.all([
      api.get("/api/properties?status=all", token),
      api.get("/api/valuations", token),
      api.get("/api/mortgage/enquiries", token),
      api.get("/api/enquiries", token),
      api.get("/api/viewings", token),
    ]);
    setProperties(p);
    setValuations(v);
    setMortgages(m);
    setEnquiries(e);
    setViewings(view);
  };

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, [token]);

  const createProperty = async (e) => {
    e.preventDefault();
    try {
      await api.post(
        "/api/properties",
        { ...form, price: Number(form.price), bedrooms: Number(form.bedrooms), bathrooms: Number(form.bathrooms) },
        token
      );
      setForm(blankProperty);
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  const toggleAvailable = async (p) => {
    await api.put(`/api/properties/${p.id}`, { just_available: !p.just_available }, token);
    await load();
  };

  return (
    <div className="container dashboard">
      <h1>Agent dashboard</h1>
      <p className="muted">Welcome, {user.full_name}</p>
      {error && <div className="alert">{error}</div>}

      <div className="dashboard-grid">
        <div className="stat"><span className="muted">Listings</span><strong>{properties.length}</strong></div>
        <div className="stat"><span className="muted">Enquiries</span><strong>{enquiries.length}</strong></div>
        <div className="stat"><span className="muted">Viewings</span><strong>{viewings.length}</strong></div>
        <div className="stat"><span className="muted">Valuations</span><strong>{valuations.filter((v) => v.status === "pending").length}</strong></div>
      </div>

      <div className="panel">
        <h3>New listing</h3>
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
          <button className="btn btn-primary" type="submit">Publish</button>
        </form>
      </div>

      <div className="panel">
        <h3>Your listings</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Ref</th><th>Title</th><th>Price</th><th>Just available</th></tr>
            </thead>
            <tbody>
              {properties.map((p) => (
                <tr key={p.id}>
                  <td>{p.reference}</td>
                  <td>{p.title}</td>
                  <td>{formatPrice(p.price, p.listing_type)}</td>
                  <td>
                    <button className="btn btn-sm btn-ghost" type="button" onClick={() => toggleAvailable(p)}>
                      {p.just_available ? "Yes — turn off" : "No — turn on"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="panel">
        <h3>Enquiries</h3>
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
                  await load();
                }}
              >
                {LEAD_STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h3>Viewing requests</h3>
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
                  await load();
                }}
              >
                {VIEWING_STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </li>
          ))}
        </ul>
      </div>

      <EnquiryTables
        valuations={valuations}
        mortgages={mortgages}
        onValStatus={async (id, status) => {
          await api.patch(`/api/valuations/${id}`, { status }, token);
          await load();
        }}
        onMortgageStatus={async (id, status) => {
          await api.patch(`/api/mortgage/enquiries/${id}`, { status }, token);
          await load();
        }}
      />
    </div>
  );
}
