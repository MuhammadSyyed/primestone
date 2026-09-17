import { Link } from "react-router-dom";
import { formatPrice } from "../api/client";

function daysAgo(iso) {
  if (!iso) return null;
  const days = Math.floor((Date.now() - new Date(iso).getTime()) / 86400000);
  if (days <= 0) return "Today";
  if (days === 1) return "1 day ago";
  return `${days} days ago`;
}

export default function PropertyCard({ property, onToggleFavourite, isFavourite }) {
  const chips = [];
  if (property.parking) chips.push("Parking");
  if (property.garden) chips.push("Garden");
  if (property.garage) chips.push("Garage");
  if (property.balcony) chips.push("Balcony");

  return (
    <article className="card fade-up property-card">
      <div className="card-media">
        <Link to={`/properties/${property.reference}`}>
          <img
            src={property.image_url || "https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=800"}
            alt={property.title}
          />
        </Link>
        {onToggleFavourite && (
          <button
            type="button"
            className={`fav-btn ${isFavourite ? "active" : ""}`}
            aria-label={isFavourite ? "Remove favourite" : "Save property"}
            onClick={(e) => {
              e.preventDefault();
              onToggleFavourite(property);
            }}
          >
            {isFavourite ? "★" : "☆"}
          </button>
        )}
      </div>
      <div className="card-body">
        <div className="badge-row">
          <span className={`badge ${property.listing_type === "sale" ? "badge-sale" : "badge-rent"}`}>
            {property.listing_type === "sale" ? "For Sale" : "To Let"}
          </span>
          {property.just_available && <span className="badge badge-accent">New</span>}
          {property.featured && <span className="badge badge-accent">Featured</span>}
          {property.recently_reduced && <span className="badge">Price reduced</span>}
          {property.under_offer && <span className="badge">Under offer</span>}
        </div>
        <h3>
          <Link to={`/properties/${property.reference}`}>{property.title}</Link>
        </h3>
        <p className="muted card-location">
          {property.town || property.address}
          {property.postcode ? ` · ${property.postcode}` : ""}
          {property.distance_miles != null ? ` · ${property.distance_miles} mi` : ""}
        </p>
        <p className="card-price">{formatPrice(property.price, property.listing_type)}</p>
        <p className="muted card-meta">
          {property.bedrooms > 0 ? `${property.bedrooms} bed` : ""}
          {property.bathrooms > 0 ? ` · ${property.bathrooms} bath` : ""}
          {` · ${property.property_type}`}
        </p>
        {chips.length > 0 && (
          <p className="feature-chips">
            {chips.map((c) => (
              <span key={c}>{c}</span>
            ))}
          </p>
        )}
        <div className="card-footer">
          <span className="muted">{daysAgo(property.created_at)}</span>
          <Link className="btn btn-ghost btn-sm" to={`/properties/${property.reference}`}>
            View property
          </Link>
        </div>
      </div>
    </article>
  );
}
