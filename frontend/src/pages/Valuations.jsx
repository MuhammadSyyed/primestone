import { useEffect, useState } from "react";
import { api } from "../api/client";
import { PROPERTY_TYPES } from "../constants/site";
import { useAuth } from "../context/AuthContext";

export default function Valuations() {
  const { token, user } = useAuth();
  const [tab, setTab] = useState("instant");
  const [instant, setInstant] = useState({
    property_type: "House",
    bedrooms: 3,
    listing_type: "sale",
    postcode_area: "M25",
  });
  const [estimate, setEstimate] = useState(null);
  const [form, setForm] = useState({
    valuation_type: "sales",
    full_name: user?.full_name || "",
    email: user?.email || "",
    phone: user?.phone || "",
    property_address: "",
    property_type: "House",
    bedrooms: 3,
    expected_price: "",
    preferred_at: "",
    notes: "",
  });
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user) return;
    setForm((f) => ({
      ...f,
      full_name: f.full_name || user.full_name || "",
      email: f.email || user.email || "",
      phone: f.phone || user.phone || "",
    }));
  }, [user]);

  const runInstant = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const result = await api.post("/api/valuations/instant", {
        ...instant,
        bedrooms: Number(instant.bedrooms),
      });
      setEstimate(result);
    } catch (err) {
      setError(err.message);
    }
  };

  const submitRequest = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await api.post(
        "/api/valuations",
        {
          ...form,
          bedrooms: Number(form.bedrooms),
          expected_price: form.expected_price ? Number(form.expected_price) : null,
          preferred_at: form.preferred_at || null,
        },
        token
      );
      setMessage("Valuation request submitted. We will be in touch shortly.");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <>
      <div className="page-hero">
        <div className="container">
          <h1>Property valuations</h1>
          <p className="page-hero-lead">
            Instant online estimate or book a free market appraisal.
          </p>
        </div>
      </div>
      <section className="section">
        <div className="container-form">
          <div className="tabs" role="tablist" aria-label="Valuation options">
            {[
              ["instant", "Instant online"],
              ["sales", "Sales valuation"],
              ["lettings", "Lettings valuation"],
            ].map(([key, label]) => (
              <button
                key={key}
                type="button"
                role="tab"
                aria-selected={tab === key}
                className={`tab ${tab === key ? "active" : ""}`}
                onClick={() => {
                  setTab(key);
                  if (key === "sales" || key === "lettings") {
                    setForm((f) => ({ ...f, valuation_type: key }));
                  }
                }}
              >
                {label}
              </button>
            ))}
          </div>

          {error && <div className="alert">{error}</div>}
          {message && <div className="alert alert-success">{message}</div>}

          {tab === "instant" ? (
            <form className="panel form" onSubmit={runInstant}>
              <h2>Instant online valuation</h2>
              <div className="form-row two">
                <label className="label">
                  Property type
                  <select
                    className="select"
                    value={instant.property_type}
                    onChange={(e) => setInstant({ ...instant, property_type: e.target.value })}
                  >
                    {PROPERTY_TYPES.filter((t) => t !== "All" && t !== "Residential").map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </label>
                <label className="label">
                  Bedrooms
                  <input
                    className="input"
                    type="number"
                    min="0"
                    value={instant.bedrooms}
                    onChange={(e) => setInstant({ ...instant, bedrooms: e.target.value })}
                  />
                </label>
              </div>
              <div className="form-row two">
                <label className="label">
                  Sale or rent
                  <select
                    className="select"
                    value={instant.listing_type}
                    onChange={(e) => setInstant({ ...instant, listing_type: e.target.value })}
                  >
                    <option value="sale">Sale</option>
                    <option value="rent">Rent (pcm)</option>
                  </select>
                </label>
                <label className="label">
                  Postcode area
                  <input
                    className="input"
                    value={instant.postcode_area}
                    onChange={(e) => setInstant({ ...instant, postcode_area: e.target.value })}
                  />
                </label>
              </div>
              <button className="btn btn-primary" type="submit">
                Get estimate
              </button>
              {estimate && (
                <div className="estimate-result">
                  <p>
                    Estimated range:{" "}
                    <strong>
                      £{estimate.estimated_low.toLocaleString()} – £{estimate.estimated_high.toLocaleString()}
                    </strong>
                  </p>
                  <p>
                    Mid estimate: <strong>£{estimate.estimated_mid.toLocaleString()}</strong>
                  </p>
                  <p className="muted" style={{ margin: 0, fontSize: "0.9rem" }}>
                    {estimate.disclaimer}
                  </p>
                </div>
              )}
            </form>
          ) : (
            <form className="panel form" onSubmit={submitRequest}>
              <h2>{tab === "sales" ? "Free sales valuation" : "Free lettings valuation"}</h2>
              <div className="form-row two">
                <label className="label">
                  Full name
                  <input
                    className="input"
                    required
                    value={form.full_name}
                    onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                  />
                </label>
                <label className="label">
                  Email
                  <input
                    className="input"
                    type="email"
                    required
                    value={form.email}
                    onChange={(e) => setForm({ ...form, email: e.target.value })}
                  />
                </label>
              </div>
              <div className="form-row two">
                <label className="label">
                  Phone
                  <input
                    className="input"
                    value={form.phone}
                    onChange={(e) => setForm({ ...form, phone: e.target.value })}
                  />
                </label>
                <label className="label">
                  Preferred date & time
                  <input
                    className="input"
                    type="datetime-local"
                    value={form.preferred_at}
                    onChange={(e) => setForm({ ...form, preferred_at: e.target.value })}
                  />
                </label>
              </div>
              <label className="label">
                Property address
                <input
                  className="input"
                  required
                  value={form.property_address}
                  onChange={(e) => setForm({ ...form, property_address: e.target.value })}
                />
              </label>
              <div className="form-row two">
                <label className="label">
                  Type
                  <select
                    className="select"
                    value={form.property_type}
                    onChange={(e) => setForm({ ...form, property_type: e.target.value })}
                  >
                    {PROPERTY_TYPES.filter((t) => t !== "All" && t !== "Residential").map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </label>
                <label className="label">
                  Bedrooms
                  <input
                    className="input"
                    type="number"
                    min="0"
                    value={form.bedrooms}
                    onChange={(e) => setForm({ ...form, bedrooms: e.target.value })}
                  />
                </label>
              </div>
              <label className="label">
                Expected {tab === "lettings" ? "rent (pcm)" : "price"}
                <input
                  className="input"
                  type="number"
                  value={form.expected_price}
                  onChange={(e) => setForm({ ...form, expected_price: e.target.value })}
                />
              </label>
              <label className="label">
                Notes
                <textarea
                  className="textarea"
                  value={form.notes}
                  onChange={(e) => setForm({ ...form, notes: e.target.value })}
                />
              </label>
              <button className="btn btn-primary" type="submit">
                Request free valuation
              </button>
            </form>
          )}
        </div>
      </section>
    </>
  );
}
