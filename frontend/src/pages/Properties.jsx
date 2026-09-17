import { useEffect, useState } from "react";
import { api } from "../api/client";
import {
  FEATURE_FILTERS,
  FURNISHING_OPTIONS,
  PROPERTY_TYPES,
  RADIUS_OPTIONS,
  TENURE_OPTIONS,
} from "../constants/site";
import PropertyCard from "../components/PropertyCard";
import PropertyMap from "../components/PropertyMap";
import { useAuth } from "../context/AuthContext";

const empty = {
  listing_type: "",
  property_type: "All",
  postcode: "",
  town: "",
  radius_miles: "",
  min_beds: "",
  min_baths: "",
  min_price: "",
  max_price: "",
  min_floor_area: "",
  furnished: "",
  tenure: "",
  just_available: false,
  featured: false,
  recently_reduced: false,
  new_build: false,
  chain_free: false,
  pets_allowed: false,
  bills_included: false,
  students_ok: false,
  q: "",
};

export default function Properties() {
  const { token, user } = useAuth();
  const [filters, setFilters] = useState(empty);
  const [features, setFeatures] = useState({});
  const [advanced, setAdvanced] = useState(false);
  const [items, setItems] = useState([]);
  const [favIds, setFavIds] = useState(new Set());
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saveMsg, setSaveMsg] = useState("");

  const loadFavs = async () => {
    if (!token || !user || user.role === "partner") return;
    try {
      const data = await api.get("/api/favourites", token);
      setFavIds(new Set(data.map((f) => f.property_id)));
    } catch {
      /* ignore */
    }
  };

  const load = async (f = filters, feat = features) => {
    setLoading(true);
    setError("");
    const params = new URLSearchParams();
    if (f.property_type && f.property_type !== "All") params.set("property_type", f.property_type);
    if (f.listing_type) params.set("listing_type", f.listing_type);
    if (f.min_beds) params.set("min_beds", f.min_beds);
    if (f.min_baths) params.set("min_baths", f.min_baths);
    if (f.min_price) params.set("min_price", f.min_price);
    if (f.max_price) params.set("max_price", f.max_price);
    if (f.min_floor_area) params.set("min_floor_area", f.min_floor_area);
    if (f.postcode) params.set("postcode", f.postcode);
    if (f.town) params.set("town", f.town);
    if (f.radius_miles) params.set("radius_miles", f.radius_miles);
    if (f.furnished) params.set("furnished", f.furnished);
    if (f.tenure) params.set("tenure", f.tenure);
    if (f.just_available) params.set("just_available", "true");
    if (f.featured) params.set("featured", "true");
    if (f.recently_reduced) params.set("recently_reduced", "true");
    if (f.new_build) params.set("new_build", "true");
    if (f.chain_free) params.set("chain_free", "true");
    if (f.pets_allowed) params.set("pets_allowed", "true");
    if (f.bills_included) params.set("bills_included", "true");
    if (f.students_ok) params.set("students_ok", "true");
    if (f.q) params.set("q", f.q);
    Object.entries(feat).forEach(([k, v]) => {
      if (v) params.set(k, "true");
    });
    try {
      const data = await api.get(`/api/properties?${params}`, token);
      setItems(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    loadFavs();
  }, [token]);

  const onChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFilters((prev) => ({ ...prev, [name]: type === "checkbox" ? checked : value }));
  };

  const toggleFavourite = async (property) => {
    if (!token) {
      setError("Sign in to save properties.");
      return;
    }
    try {
      if (favIds.has(property.id)) {
        await api.delete(`/api/favourites/${property.id}`, token);
        setFavIds((prev) => {
          const next = new Set(prev);
          next.delete(property.id);
          return next;
        });
      } else {
        await api.post(`/api/favourites/${property.id}`, {}, token);
        setFavIds((prev) => new Set(prev).add(property.id));
      }
    } catch (e) {
      setError(e.message);
    }
  };

  const saveSearch = async () => {
    if (!token) {
      setError("Sign in to save searches.");
      return;
    }
    try {
      await api.post(
        "/api/saved-searches",
        {
          name: filters.postcode
            ? `Search ${filters.postcode}`
            : filters.listing_type === "rent"
              ? "Rental search"
              : "Sales search",
          filters: { ...filters, ...features },
          alert_enabled: true,
        },
        token
      );
      setSaveMsg("Search saved — you'll see matches in your dashboard.");
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <>
      <div className="page-hero">
        <div className="container">
          <h1>Find your next home</h1>
          <p className="page-hero-lead">
            Buy or rent across North Manchester with UK-focused filters, postcode radius and map results.
          </p>
        </div>
      </div>
      <section className="section">
        <div className="container">
          <form
            className="filters filters-advanced"
            onSubmit={(e) => {
              e.preventDefault();
              load();
            }}
          >
            <div className="buy-rent-toggle">
              {[
                { value: "", label: "All" },
                { value: "sale", label: "Buy" },
                { value: "rent", label: "Rent" },
              ].map((opt) => (
                <button
                  key={opt.value || "all"}
                  type="button"
                  className={`btn btn-sm ${filters.listing_type === opt.value ? "btn-primary" : "btn-ghost"}`}
                  onClick={() => setFilters((f) => ({ ...f, listing_type: opt.value }))}
                >
                  {opt.label}
                </button>
              ))}
            </div>

            <label className="label">
              Postcode
              <input className="input" name="postcode" placeholder="e.g. M25" value={filters.postcode} onChange={onChange} />
            </label>
            <label className="label">
              Radius
              <select className="select" name="radius_miles" value={filters.radius_miles} onChange={onChange}>
                {RADIUS_OPTIONS.map((r) => (
                  <option key={r.label} value={r.value}>{r.label}</option>
                ))}
              </select>
            </label>
            <label className="label">
              Town / area
              <input className="input" name="town" value={filters.town} onChange={onChange} />
            </label>
            <label className="label">
              Type
              <select className="select" name="property_type" value={filters.property_type} onChange={onChange}>
                {PROPERTY_TYPES.map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </label>
            <label className="label">
              Min beds
              <input className="input" type="number" min="0" name="min_beds" value={filters.min_beds} onChange={onChange} />
            </label>
            <label className="label">
              Max price
              <input className="input" type="number" name="max_price" value={filters.max_price} onChange={onChange} />
            </label>

            {advanced && (
              <>
                <label className="label">
                  Min baths
                  <input className="input" type="number" min="0" name="min_baths" value={filters.min_baths} onChange={onChange} />
                </label>
                <label className="label">
                  Min price
                  <input className="input" type="number" name="min_price" value={filters.min_price} onChange={onChange} />
                </label>
                <label className="label">
                  Min floor area (sqft)
                  <input className="input" type="number" name="min_floor_area" value={filters.min_floor_area} onChange={onChange} />
                </label>
                <label className="label">
                  Tenure
                  <select className="select" name="tenure" value={filters.tenure} onChange={onChange}>
                    {TENURE_OPTIONS.map((t) => (
                      <option key={t || "any"} value={t}>{t || "Any tenure"}</option>
                    ))}
                  </select>
                </label>
                {filters.listing_type === "rent" && (
                  <label className="label">
                    Furnishing
                    <select className="select" name="furnished" value={filters.furnished} onChange={onChange}>
                      {FURNISHING_OPTIONS.map((t) => (
                        <option key={t || "any"} value={t}>{t || "Any"}</option>
                      ))}
                    </select>
                  </label>
                )}
                <label className="label">
                  Keywords
                  <input className="input" name="q" value={filters.q} onChange={onChange} />
                </label>
                <div className="feature-grid">
                  {[
                    ["just_available", "Just available"],
                    ["featured", "Featured"],
                    ["recently_reduced", "Price reduced"],
                    ["new_build", "New build"],
                    ["chain_free", "Chain-free"],
                    ...(filters.listing_type === "rent"
                      ? [
                          ["pets_allowed", "Pets"],
                          ["bills_included", "Bills included"],
                          ["students_ok", "Students OK"],
                        ]
                      : []),
                  ].map(([name, label]) => (
                    <label key={name} className="checkbox">
                      <input type="checkbox" name={name} checked={!!filters[name]} onChange={onChange} /> {label}
                    </label>
                  ))}
                  {FEATURE_FILTERS.map((f) => (
                    <label key={f.key} className="checkbox">
                      <input
                        type="checkbox"
                        checked={!!features[f.key]}
                        onChange={(e) => setFeatures((prev) => ({ ...prev, [f.key]: e.target.checked }))}
                      />{" "}
                      {f.label}
                    </label>
                  ))}
                </div>
              </>
            )}

            <div className="filter-actions">
              <button className="btn btn-primary" type="submit">Search</button>
              <button className="btn btn-ghost" type="button" onClick={() => setAdvanced((v) => !v)}>
                {advanced ? "Hide advanced" : "Advanced filters"}
              </button>
              <button className="btn btn-ghost" type="button" onClick={saveSearch}>
                Save search
              </button>
              <button
                className="btn btn-ghost"
                type="button"
                onClick={() => {
                  setFilters(empty);
                  setFeatures({});
                  load(empty, {});
                }}
              >
                Clear filters
              </button>
            </div>
          </form>

          {error && <div className="alert">{error}</div>}
          {saveMsg && <div className="alert alert-success">{saveMsg}</div>}

          <PropertyMap properties={items} />

          {loading ? (
            <div className="loading-block" role="status">Loading properties…</div>
          ) : items.length === 0 ? (
            <div className="empty">
              No properties match your filters.
              <div className="empty-actions">
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => {
                    setFilters(empty);
                    setFeatures({});
                    load(empty, {});
                  }}
                >
                  Clear filters
                </button>
              </div>
            </div>
          ) : (
            <>
              <div className="results-meta">
                <p className="muted" style={{ margin: 0 }}>
                  {items.length} {items.length === 1 ? "property" : "properties"}
                </p>
              </div>
              <div className="grid grid-3">
                {items.map((p) => (
                  <PropertyCard
                    key={p.id}
                    property={p}
                    isFavourite={favIds.has(p.id)}
                    onToggleFavourite={user ? toggleFavourite : undefined}
                  />
                ))}
              </div>
            </>
          )}
        </div>
      </section>
    </>
  );
}
