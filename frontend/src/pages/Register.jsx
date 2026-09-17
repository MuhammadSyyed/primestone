import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { DASHBOARD_PATH } from "../constants/site";
import BrandLogo from "../components/BrandLogo";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    password: "",
    role: "buyer",
  });
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const user = await register(form);
      navigate(DASHBOARD_PATH[user.role] || "/");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <section className="section">
      <div className="container auth-card" style={{ maxWidth: 520 }}>
        <form className="panel panel-invert form" onSubmit={submit}>
          <div className="auth-logo">
            <BrandLogo variant="auth" />
          </div>
          <h1>Create account</h1>
          <p className="muted" style={{ marginTop: "-0.35rem" }}>
            Register as a buyer, landlord, or partner agent.
          </p>
          {error && <div className="alert" role="alert">{error}</div>}
          <label className="label">
            Full name
            <input
              className="input"
              required
              autoComplete="name"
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
              autoComplete="email"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
            />
          </label>
          <label className="label">
            Phone
            <span className="field-hint">Optional — helps agents reach you faster</span>
            <input
              className="input"
              type="tel"
              autoComplete="tel"
              value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
            />
          </label>
          <label className="label">
            I am a
            <select
              className="select"
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
            >
              <option value="buyer">Buyer / Tenant</option>
              <option value="landlord">Landlord / Seller</option>
              <option value="partner">Partner / Third-party agent</option>
            </select>
          </label>
          <label className="label">
            Password
            <span className="field-hint">At least 6 characters</span>
            <input
              className="input"
              type="password"
              required
              minLength={6}
              autoComplete="new-password"
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
            />
          </label>
          <div className="form-actions">
            <button className="btn btn-primary btn-block" type="submit">
              Register
            </button>
          </div>
          <p className="muted" style={{ marginBottom: 0 }}>
            Already registered? <Link to="/login">Sign in</Link>
          </p>
        </form>
      </div>
    </section>
  );
}
