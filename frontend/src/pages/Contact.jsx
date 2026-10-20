import { useEffect, useState } from "react";
import { api } from "../api/client";
import { SITE } from "../constants/site";
import BrandLogo from "../components/BrandLogo";
import { useAuth } from "../context/AuthContext";

export default function Contact() {
  const { token, user } = useAuth();
  const [form, setForm] = useState({
    full_name: user?.full_name || "",
    email: user?.email || "",
    phone: user?.phone || "",
    subject: "",
    message: "",
  });
  const [ok, setOk] = useState("");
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

  const submit = async (e) => {
    e.preventDefault();
    setOk("");
    setError("");
    try {
      await api.post("/api/contact", form, token);
      setOk("Message sent. We will reply as soon as we can.");
      setForm((f) => ({ ...f, subject: "", message: "" }));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <>
      <div className="page-hero">
        <div className="container">
          <h1>Contact us</h1>
          <p className="page-hero-lead">
            Phone, email, or send a message — we are here to help.
          </p>
        </div>
      </div>
      <section className="section">
        <div className="container detail-layout">
          <form className="panel form" onSubmit={submit}>
            <h2>Send a message</h2>
            {error && <div className="alert">{error}</div>}
            {ok && <div className="alert alert-success">{ok}</div>}
            <div className="form-row two">
              <label className="label">
                Name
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
            <label className="label">
              Phone
              <input
                className="input"
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
              />
            </label>
            <label className="label">
              Subject
              <input
                className="input"
                value={form.subject}
                onChange={(e) => setForm({ ...form, subject: e.target.value })}
              />
            </label>
            <label className="label">
              Message
              <textarea
                className="textarea"
                required
                value={form.message}
                onChange={(e) => setForm({ ...form, message: e.target.value })}
              />
            </label>
            <button className="btn btn-primary" type="submit">
              Send
            </button>
          </form>
          {/* <aside className="panel stack">
            <div>
              <BrandLogo variant="panel" className="contact-brand-logo" />
              <p>{SITE.address}</p>
              <p>
                <a href={`tel:${SITE.phone.replace(/\s/g, "")}`}>{SITE.phone}</a>
              </p>
              <p>
                <a href={`mailto:${SITE.email}`}>{SITE.email}</a>
              </p>
            </div>
            <p className="muted" style={{ fontSize: "0.9rem", margin: 0 }}>
              Redress scheme: {SITE.ombudsman}
              <br />
              Client Money Protection: {SITE.cmp}
            </p>
          </aside> */}
          <aside className="panel stack">
            <div>
              <h2>Contact us</h2>
              <a
                href={`https://wa.me/${SITE.phone.replace(/\D/g, "")}`}
                target="_blank"
                rel="noopener noreferrer"
                className="whatsapp-contact"
                aria-label={`Contact us on WhatsApp at ${SITE.phone}`}
              >
                <i className="fab fa-whatsapp" aria-hidden="true" />
                <span>{SITE.phone}</span>
              </a>
            </div>
          </aside>
        </div>
      </section>
    </>
  );
}
