import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, formatPrice } from "../../api/client";
import { PROPERTY_TYPES } from "../../constants/site";
import { useAuth } from "../../context/AuthContext";

const blank = {
  title: "",
  property_type: "House",
  listing_type: "sale",
  bedrooms: 3,
  bathrooms: 1,
  reception_rooms: 1,
  price: "",
  address: "",
  postcode: "",
  town: "Prestwich",
  county: "Greater Manchester",
  description: "",
  image_url: "",
  garden: false,
  parking: false,
  tenure: "freehold",
  epc_rating: "C",
  council_tax_band: "C",
  latitude: 53.533,
  longitude: -2.283,
};

export default function PartnerDashboard() {
  const { token, user } = useAuth();
  const [properties, setProperties] = useState([]);
  const [stats, setStats] = useState(null);
  const [deals, setDeals] = useState([]);
  const [enquiries, setEnquiries] = useState([]);
  const [viewings, setViewings] = useState([]);
  const [form, setForm] = useState(blank);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const load = async () => {
    const [p, s, d, e, v] = await Promise.all([
      api.get("/api/partner/properties", token),
      api.get("/api/partner/stats", token),
      api.get("/api/partner/deals", token),
      api.get("/api/enquiries", token),
      api.get("/api/viewings", token),
    ]);
    setProperties(p);
    setStats(s);
    setDeals(d);
    setEnquiries(e);
    setViewings(v);
  };

  useEffect(() => {
    load().catch((err) => setError(err.message));
  }, [token]);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await api.post(
        "/api/properties",
        {
          ...form,
          price: Number(form.price),
          bedrooms: Number(form.bedrooms),
          bathrooms: Number(form.bathrooms),
          reception_rooms: Number(form.reception_rooms),
          latitude: Number(form.latitude),
          longitude: Number(form.longitude),
          image_urls: form.image_url ? [form.image_url] : [],
        },
        token
      );
      setForm(blank);
      setMessage("Listing submitted for admin approval.");
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="container dashboard">
      <h1>Partner dashboard</h1>
      <p className="muted">
        {user.full_name} · status: <strong>{user.partner_status}</strong>
        {user.partner_status !== "verified" && " — wait for admin verification before submitting many listings."}
      </p>
      {error && <div className="alert">{error}</div>}
      {message && <div className="alert alert-success">{message}</div>}

      {stats && (
        <div className="dashboard-grid">
          <div className="stat"><span className="muted">Properties</span><strong>{stats.properties}</strong></div>
          <div className="stat"><span className="muted">Views</span><strong>{stats.views}</strong></div>
          <div className="stat"><span className="muted">Favourites</span><strong>{stats.favourites}</strong></div>
          <div className="stat"><span className="muted">Enquiries</span><strong>{stats.enquiries}</strong></div>
          <div className="stat"><span className="muted">Viewings</span><strong>{stats.viewings}</strong></div>
          <div className="stat"><span className="muted">Conversion</span><strong>{stats.conversion_rate}%</strong></div>
        </div>
      )}

      <div className="panel">
        <h3>Submit property</h3>
        <form className="form form-grid" onSubmit={submit}>
          <label className="label">Title<input className="input" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} /></label>
          <label className="label">
            Type
            <select className="select" value={form.property_type} onChange={(e) => setForm({ ...form, property_type: e.target.value })}>
              {PROPERTY_TYPES.filter((t) => t !== "All" && t !== "Residential").map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </label>
          <label className="label">
            Listing
            <select className="select" value={form.listing_type} onChange={(e) => setForm({ ...form, listing_type: e.target.value })}>
              <option value="sale">Sale</option>
              <option value="rent">Rent</option>
            </select>
          </label>
          <label className="label">Price<input className="input" type="number" required value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} /></label>
          <label className="label">Beds<input className="input" type="number" value={form.bedrooms} onChange={(e) => setForm({ ...form, bedrooms: e.target.value })} /></label>
          <label className="label">Baths<input className="input" type="number" value={form.bathrooms} onChange={(e) => setForm({ ...form, bathrooms: e.target.value })} /></label>
          <label className="label">Address<input className="input" required value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} /></label>
          <label className="label">Postcode<input className="input" value={form.postcode} onChange={(e) => setForm({ ...form, postcode: e.target.value })} /></label>
          <label className="label">Town<input className="input" value={form.town} onChange={(e) => setForm({ ...form, town: e.target.value })} /></label>
          <label className="label">Image URL<input className="input" value={form.image_url} onChange={(e) => setForm({ ...form, image_url: e.target.value })} /></label>
          <label className="label" style={{ gridColumn: "1 / -1" }}>
            Description
            <textarea className="textarea" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          </label>
          <label className="checkbox"><input type="checkbox" checked={form.garden} onChange={(e) => setForm({ ...form, garden: e.target.checked })} /> Garden</label>
          <label className="checkbox"><input type="checkbox" checked={form.parking} onChange={(e) => setForm({ ...form, parking: e.target.checked })} /> Parking</label>
          <button className="btn btn-primary" type="submit">Submit for approval</button>
        </form>
      </div>

      <div className="panel">
        <h3>Your listings</h3>
        {properties.length === 0 ? (
          <div className="empty">No listings submitted yet.</div>
        ) : (
          <ul className="list-rows">
            {properties.map((p) => (
              <li key={p.id}>
                <div>
                  <Link to={`/properties/${p.reference}`}>{p.title}</Link>
                  <div className="muted">{formatPrice(p.price, p.listing_type)} · {p.approval_status}</div>
                  {p.rejection_reason && <div className="muted">Reason: {p.rejection_reason}</div>}
                </div>
                <span className="status-pill">{p.approval_status}</span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="panel">
        <h3>Commission & statements</h3>
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Property</th>
                <th>Status</th>
                <th>Expected profit</th>
                <th>Partner share</th>
              </tr>
            </thead>
            <tbody>
              {deals.length === 0 ? (
                <tr>
                  <td colSpan={4} className="muted">No deals yet.</td>
                </tr>
              ) : (
                deals.map((d) => (
                  <tr key={d.id}>
                    <td>{d.property?.title || d.property_id}</td>
                    <td>{d.status}</td>
                    <td>{d.expected_profit != null ? `£${d.expected_profit.toLocaleString()}` : "—"}</td>
                    <td>{d.partner_share != null ? `£${d.partner_share.toLocaleString()}` : "—"}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="panel">
        <h3>Enquiries & viewings</h3>
        <p className="muted">{enquiries.length} enquiries · {viewings.length} viewings on your listings</p>
        <ul>
          {enquiries.slice(0, 8).map((e) => (
            <li key={e.id}>{e.full_name} on {e.property?.reference} — {e.status}</li>
          ))}
          {viewings.slice(0, 8).map((v) => (
            <li key={v.id}>Viewing {v.property?.reference} — {v.status}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}
