import { Link } from "react-router-dom";
import { SITE } from "../constants/site";
import BrandLogo from "./BrandLogo";

export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="container">
        <div className="footer-grid">
          <div>
            <Link to="/" className="footer-brand-link" aria-label={SITE.name}>
              <BrandLogo variant="footer" />
            </Link>
            <p className="footer-meta">
              Serving North Manchester since {SITE.established}. Sales, lettings, and valuations
              with a personal touch.
            </p>
          </div>
          {/* <div>
            <strong className="footer-heading">Visit</strong>
            <p className="footer-meta">{SITE.address}</p>
            <p className="footer-meta">Also: {SITE.associateOffices.join(", ")}</p>
          </div> */}
          {/* <div>
            <strong className="footer-heading">Contact</strong>
            <p className="footer-meta">
              <a href={`tel:${SITE.phone.replace(/\s/g, "")}`}>{SITE.phone}</a>
            </p>
            <p className="footer-meta">
              <a href={`mailto:${SITE.email}`}>{SITE.email}</a>
            </p>
            <p className="footer-meta">
              <Link to="/contact">Send a message</Link>
            </p>
          </div> */}
        </div>
        <div className="footer-bottom">
          <span>
            © {new Date().getFullYear()} {SITE.name}
          </span>
          {/* <span>
            {SITE.ombudsman} · Client Money Protection: {SITE.cmp}
          </span> */}
        </div>
      </div>
    </footer>
  );
}
