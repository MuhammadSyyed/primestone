import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { SITE } from "../constants/site";
import BrandLogo from "../components/BrandLogo";
import PropertyCard from "../components/PropertyCard";

export default function Home() {
  const [featured, setFeatured] = useState([]);
  const [testimonials, setTestimonials] = useState([]);

  useEffect(() => {
    api
      .get("/api/properties?featured=true")
      .then((d) => {
        if (d.length) setFeatured(d.slice(0, 3));
        else return api.get("/api/properties?just_available=true").then((x) => setFeatured(x.slice(0, 3)));
      })
      .catch(() => {});
    api.get("/api/testimonials").then(setTestimonials).catch(() => {});
  }, []);

  return (
    <>
      <section className="hero">
        <div className="hero-media" aria-hidden="true" />
        <div className="container hero-content fade-up">
          <BrandLogo variant="hero" className="hero-brand-logo" />
          <h1>{SITE.tagline}</h1>
          <p className="hero-lead">
            Buying, selling, or renting — personal service across Prestwich and North Manchester
            since {SITE.established}.
          </p>
          <div className="hero-actions">
            <Link to="/properties" className="btn btn-accent">
              Browse properties
            </Link>
            <Link to="/valuations" className="btn btn-outline-inverse">
              Instant valuation
            </Link>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <h2 className="section-title">How can we help?</h2>
          <p className="section-lead">
            Dedicated sales and lettings teams with bespoke packages for your goals.
          </p>
          <div className="grid grid-3" style={{ marginTop: "1.5rem" }}>
            {[
              {
                title: "Register",
                text: "Get the latest matching properties direct to your inbox.",
                to: "/alerts",
              },
              {
                title: "Free valuations",
                text: "Find out how much your property is worth — sales or lettings.",
                to: "/valuations",
              },
              {
                title: "Testimonials",
                text: "See why North Manchester chooses PrimeStone.",
                to: "/#testimonials",
              },
            ].map((item) => (
              <Link key={item.title} to={item.to} className="panel help-card fade-up">
                <h3>{item.title}</h3>
                <p className="muted" style={{ marginBottom: 0 }}>
                  {item.text}
                </p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      <section className="section section-muted">
        <div className="container">
          <div className="section-head">
            <div>
              <h2 className="section-title">Just available</h2>
              <p className="section-lead">Fresh listings across houses, flats, and more.</p>
            </div>
            <Link to="/properties" className="btn btn-outline">
              View all
            </Link>
          </div>
          <div className="grid grid-auto">
            {featured.length ? (
              featured.map((p) => <PropertyCard key={p.id} property={p} />)
            ) : (
              <div className="empty">
                No featured listings yet.
                <div className="empty-actions">
                  <Link to="/properties" className="btn btn-primary btn-sm">
                    Browse all properties
                  </Link>
                </div>
              </div>
            )}
          </div>
        </div>
      </section>

      <section className="section" id="testimonials">
        <div className="container">
          <h2 className="section-title">What our clients say</h2>
          <div className="grid grid-auto" style={{ marginTop: "1.5rem" }}>
            {testimonials.slice(0, 4).map((t) => (
              <blockquote key={t.id} className="panel fade-up" style={{ margin: 0 }}>
                <p className="quote">“{t.content}”</p>
                <footer className="muted">— {t.author_name}</footer>
              </blockquote>
            ))}
          </div>
        </div>
      </section>
    </>
  );
}
