import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, formatPrice } from "../api/client";
import PropertyMap from "../components/PropertyMap";
import { useAuth } from "../context/AuthContext";

export default function PropertyDetail() {
  const { reference } = useParams();
  const { token, user } = useAuth();
  const [property, setProperty] = useState(null);
  const [activeImage, setActiveImage] = useState(0);
  const [lightbox, setLightbox] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isFav, setIsFav] = useState(false);
  const [calc, setCalc] = useState(null);
  const [mortgageForm, setMortgageForm] = useState({
    amount_to_borrow: "",
    annual_interest_rate: 4.5,
    years: 25,
  });
  const [enquiry, setEnquiry] = useState({ full_name: "", email: "", phone: "", message: "" });
  const [viewingAt, setViewingAt] = useState("");
  const [application, setApplication] = useState({
    household_size: 1,
    employment_status: "employed",
    notes: "",
  });

  useEffect(() => {
    api
      .get(`/api/properties/${reference}`)
      .then((p) => {
        setProperty(p);
        setMortgageForm((f) => ({
          ...f,
          amount_to_borrow: Math.round(p.price * 0.9),
        }));
        setEnquiry((e) => ({
          ...e,
          full_name: user?.full_name || e.full_name,
          email: user?.email || e.email,
          phone: user?.phone || e.phone,
        }));
      })
      .catch((e) => setError(e.message));
  }, [reference, user]);

  useEffect(() => {
    if (!token || !property) return;
    api
      .get("/api/favourites", token)
      .then((rows) => setIsFav(rows.some((r) => r.property_id === property.id)))
      .catch(() => {});
  }, [token, property]);

  useEffect(() => {
    if (!lightbox) return undefined;
    const onKey = (e) => {
      if (e.key === "Escape") setLightbox(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [lightbox]);

  const images = property
    ? (property.images?.length
        ? property.images.map((i) => i.url)
        : [property.image_url || "https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=1200"])
    : [];

  const toggleFav = async () => {
    if (!token) {
      setError("Sign in to save properties.");
      return;
    }
    try {
      if (isFav) {
        await api.delete(`/api/favourites/${property.id}`, token);
        setIsFav(false);
      } else {
        await api.post(`/api/favourites/${property.id}`, {}, token);
        setIsFav(true);
      }
    } catch (e) {
      setError(e.message);
    }
  };

  const share = async () => {
    const url = window.location.href;
    try {
      await navigator.clipboard.writeText(url);
      setMessage("Link copied to clipboard.");
    } catch {
      setMessage(url);
    }
  };

  const runCalc = async (e) => {
    e.preventDefault();
    if (!property) return;
    try {
      const result = await api.post("/api/mortgage/calculate", {
        property_price: property.price,
        amount_to_borrow: Number(mortgageForm.amount_to_borrow),
        annual_interest_rate: Number(mortgageForm.annual_interest_rate),
        years: Number(mortgageForm.years),
      });
      setCalc(result);
    } catch (err) {
      setError(err.message);
    }
  };

  const sendEnquiry = async (e) => {
    e.preventDefault();
    setMessage("");
    try {
      await api.post(
        "/api/enquiries",
        { ...enquiry, property_id: property.id },
        token
      );
      setMessage("Enquiry sent — an agent will be in touch.");
      setEnquiry((prev) => ({ ...prev, message: "" }));
    } catch (err) {
      setError(err.message);
    }
  };

  const requestViewing = async (e) => {
    e.preventDefault();
    if (!token) {
      setError("Sign in to request a viewing.");
      return;
    }
    try {
      await api.post(
        "/api/viewings",
        {
          property_id: property.id,
          preferred_at: new Date(viewingAt).toISOString(),
          notes: "Requested via property page",
        },
        token
      );
      setMessage("Viewing requested — await confirmation.");
      setViewingAt("");
    } catch (err) {
      setError(err.message);
    }
  };

  const applyRent = async (e) => {
    e.preventDefault();
    if (!token) {
      setError("Sign in to apply.");
      return;
    }
    try {
      await api.post(
        "/api/applications",
        { ...application, property_id: property.id, household_size: Number(application.household_size) },
        token
      );
      setMessage("Rental application submitted.");
    } catch (err) {
      setError(err.message);
    }
  };

  if (error && !property) {
    return (
      <div className="container section">
        <div className="alert">{error}</div>
        <Link to="/properties">Back to listings</Link>
      </div>
    );
  }

  if (!property) {
    return (
      <div className="container section">
        <p className="muted">Loading…</p>
      </div>
    );
  }

  const facts = [
    ["Bedrooms", property.bedrooms],
    ["Bathrooms", property.bathrooms],
    ["Receptions", property.reception_rooms],
    ["Type", property.property_type],
    ["Tenure", property.tenure],
    ["Floor area", property.floor_area_sqft ? `${property.floor_area_sqft} sqft` : null],
    ["Council tax", property.council_tax_band],
    ["EPC", property.epc_rating],
    ["Furnishing", property.furnishing],
    ["Heating", property.heating],
    ["Broadband", property.broadband],
    ["Available from", property.available_from],
    ["Lease years", property.lease_years],
    ["Ground rent", property.ground_rent != null ? `£${property.ground_rent}` : null],
    ["Service charge", property.service_charge != null ? `£${property.service_charge}` : null],
  ].filter(([, v]) => v != null && v !== "" && v !== 0);

  const featureLabels = [
    ["garden", "Garden"],
    ["parking", "Parking"],
    ["garage", "Garage"],
    ["balcony", "Balcony"],
    ["ensuite", "Ensuite"],
    ["conservatory", "Conservatory"],
    ["utility_room", "Utility"],
    ["home_office", "Home office"],
    ["fireplace", "Fireplace"],
    ["double_glazing", "Double glazing"],
    ["solar_panels", "Solar"],
    ["ev_charging", "EV charging"],
    ["pets_allowed", "Pets allowed"],
    ["bills_included", "Bills included"],
    ["chain_free", "Chain-free"],
    ["new_build", "New build"],
  ].filter(([k]) => property[k]);

  const publicDocs = (property.documents || []).filter((d) => d.visibility === "public");

  return (
    <section className="section">
      <div className="container detail-layout">
        <div>
          <div className="gallery">
            <button type="button" className="gallery-main" onClick={() => setLightbox(true)}>
              <img src={images[activeImage]} alt={property.title} />
            </button>
            {images.length > 1 && (
              <div className="gallery-thumbs">
                {images.map((url, i) => (
                  <button key={url + i} type="button" className={i === activeImage ? "active" : ""} onClick={() => setActiveImage(i)}>
                    <img src={url} alt="" />
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="badge-row" style={{ margin: "1rem 0" }}>
            <span className={`badge ${property.listing_type === "sale" ? "badge-sale" : "badge-rent"}`}>
              {property.listing_type === "sale" ? "For Sale" : "To Let"}
            </span>
            <span className="badge">{property.property_type}</span>
            <span className="badge">{property.reference}</span>
            {property.featured && <span className="badge badge-accent">Featured</span>}
            {property.recently_reduced && <span className="badge">Price reduced</span>}
          </div>

          <h1>{property.title}</h1>
          <p className="muted">
            {property.address}
            {property.postcode ? `, ${property.postcode}` : ""}
          </p>
          <p className="detail-price">{formatPrice(property.price, property.listing_type)}</p>
          {property.previous_price && property.recently_reduced && (
            <p className="muted">Was {formatPrice(property.previous_price, property.listing_type)}</p>
          )}

          <div className="action-row">
            <button type="button" className="btn btn-ghost" onClick={toggleFav}>
              {isFav ? "Saved ★" : "Save ☆"}
            </button>
            <button type="button" className="btn btn-ghost" onClick={share}>
              Share
            </button>
            <Link className="btn btn-ghost" to="/properties">
              Back to search
            </Link>
          </div>

          {error && <div className="alert">{error}</div>}
          {message && <div className="alert alert-success">{message}</div>}

          <div className="panel" style={{ marginTop: "1.25rem" }}>
            <h3>Description</h3>
            <p>{property.description}</p>
          </div>

          <div className="panel">
            <h3>Key facts</h3>
            <dl className="facts-grid">
              {facts.map(([label, value]) => (
                <div key={label}>
                  <dt>{label}</dt>
                  <dd>{value}</dd>
                </div>
              ))}
            </dl>
            {featureLabels.length > 0 && (
              <p className="feature-chips" style={{ marginTop: "1rem" }}>
                {featureLabels.map(([, label]) => (
                  <span key={label}>{label}</span>
                ))}
              </p>
            )}
          </div>

          {publicDocs.length > 0 && (
            <div className="panel">
              <h3>Documents</h3>
              <ul>
                {publicDocs.map((d) => (
                  <li key={d.id}>
                    <a href={d.url} target="_blank" rel="noreferrer">
                      {d.title}
                    </a>{" "}
                    <span className="muted">({d.doc_type})</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="panel">
            <h3>Location</h3>
            <PropertyMap properties={[property]} height={280} />
          </div>
        </div>

        <aside className="detail-aside">
          <div className="panel">
            <h3>Make an enquiry</h3>
            <form className="form" onSubmit={sendEnquiry}>
              <label className="label">
                Name
                <input className="input" required value={enquiry.full_name} onChange={(e) => setEnquiry({ ...enquiry, full_name: e.target.value })} />
              </label>
              <label className="label">
                Email
                <input className="input" type="email" required value={enquiry.email} onChange={(e) => setEnquiry({ ...enquiry, email: e.target.value })} />
              </label>
              <label className="label">
                Phone
                <input className="input" value={enquiry.phone} onChange={(e) => setEnquiry({ ...enquiry, phone: e.target.value })} />
              </label>
              <label className="label">
                Message
                <textarea className="textarea" required value={enquiry.message} onChange={(e) => setEnquiry({ ...enquiry, message: e.target.value })} />
              </label>
              <button className="btn btn-primary" type="submit">Send enquiry</button>
            </form>
          </div>

          <div className="panel">
            <h3>Request a viewing</h3>
            <form className="form" onSubmit={requestViewing}>
              <label className="label">
                Preferred date & time
                <input
                  className="input"
                  type="datetime-local"
                  required
                  value={viewingAt}
                  onChange={(e) => setViewingAt(e.target.value)}
                />
              </label>
              <button className="btn btn-accent" type="submit">Request viewing</button>
            </form>
          </div>

          {property.listing_type === "rent" && (
            <div className="panel">
              <h3>Apply to rent</h3>
              <form className="form" onSubmit={applyRent}>
                <label className="label">
                  Household size
                  <input
                    className="input"
                    type="number"
                    min="1"
                    value={application.household_size}
                    onChange={(e) => setApplication({ ...application, household_size: e.target.value })}
                  />
                </label>
                <label className="label">
                  Employment
                  <select
                    className="select"
                    value={application.employment_status}
                    onChange={(e) => setApplication({ ...application, employment_status: e.target.value })}
                  >
                    <option value="employed">Employed</option>
                    <option value="self-employed">Self-employed</option>
                    <option value="student">Student</option>
                    <option value="retired">Retired</option>
                    <option value="other">Other</option>
                  </select>
                </label>
                <label className="label">
                  Notes
                  <textarea
                    className="textarea"
                    value={application.notes}
                    onChange={(e) => setApplication({ ...application, notes: e.target.value })}
                  />
                </label>
                <button className="btn btn-primary" type="submit">Submit application</button>
              </form>
            </div>
          )}

          {property.listing_type === "sale" && (
            <div className="panel">
              <h3>Mortgage calculator</h3>
              <form className="form" onSubmit={runCalc}>
                <label className="label">
                  Amount to borrow
                  <input
                    className="input"
                    type="number"
                    value={mortgageForm.amount_to_borrow}
                    onChange={(e) => setMortgageForm({ ...mortgageForm, amount_to_borrow: e.target.value })}
                  />
                </label>
                <label className="label">
                  Interest rate %
                  <input
                    className="input"
                    type="number"
                    step="0.1"
                    value={mortgageForm.annual_interest_rate}
                    onChange={(e) => setMortgageForm({ ...mortgageForm, annual_interest_rate: e.target.value })}
                  />
                </label>
                <label className="label">
                  Years
                  <input
                    className="input"
                    type="number"
                    value={mortgageForm.years}
                    onChange={(e) => setMortgageForm({ ...mortgageForm, years: e.target.value })}
                  />
                </label>
                <button className="btn btn-ghost" type="submit">Calculate</button>
              </form>
              {calc && (
                <p style={{ marginTop: "0.75rem" }}>
                  Approx. repayment: <strong>£{calc.monthly_repayment.toFixed(0)}</strong> / month
                </p>
              )}
            </div>
          )}
        </aside>
      </div>

      {lightbox && (
        <div
          className="lightbox"
          role="dialog"
          aria-modal="true"
          aria-label="Property photo"
          onClick={() => setLightbox(false)}
          onKeyDown={(e) => {
            if (e.key === "Escape") setLightbox(false);
          }}
        >
          <button type="button" className="lightbox-close" onClick={() => setLightbox(false)}>
            Close
          </button>
          <img src={images[activeImage]} alt={property.title} onClick={(e) => e.stopPropagation()} />
        </div>
      )}
    </section>
  );
}
