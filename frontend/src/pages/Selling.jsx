import { Link } from "react-router-dom";
import { SITE } from "../constants/site";

export default function Selling() {
  return (
    <>
      <div className="page-hero">
        <div className="container">
          <h1>Selling with {SITE.shortName}</h1>
          <p className="page-hero-lead">
            Market appraisal, marketing, and negotiation from a trusted local team.
          </p>
        </div>
      </div>
      <section className="section">
        <div className="container-form">
          <p>
            {SITE.name} was formed in {SITE.established} and is based in Sedgley Park, Prestwich,
            North Manchester. We specialise in the sale and letting of residential property, with
            associate offices in {SITE.associateOffices.join(", ")}.
          </p>
          <p>
            As one of the area&apos;s independent estate agents, we service requirements relating to
            the sale, letting, or management of residential and commercial property — with a
            friendly, dedicated team focused on the highest standard of service.
          </p>
          <div className="panel" style={{ marginTop: "1.5rem" }}>
            <h2>Thinking of selling?</h2>
            <p className="muted">
              Book a free market appraisal and valuation with our sales team today.
            </p>
            <div className="form-actions">
              <Link to="/valuations" className="btn btn-primary">
                Book a valuation
              </Link>
              <Link to="/contact" className="btn btn-outline">
                Contact the office
              </Link>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
