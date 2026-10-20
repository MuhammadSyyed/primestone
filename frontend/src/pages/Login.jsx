import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { SAMPLE_ACCOUNTS, DASHBOARD_PATH } from "../constants/site";
import BrandLogo from "../components/BrandLogo";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const user = await login(email, password);
      navigate(DASHBOARD_PATH[user.role] || "/");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <section className="section">
      <div className="container auth-card">
        <form className="panel panel-invert form" onSubmit={submit}>
          <div className="auth-logo">
            <BrandLogo variant="auth" />
          </div>
          <h1>Sign in</h1>
          <p className="muted" style={{ marginTop: "-0.35rem" }}>
            Access your dashboard, saved properties, and alerts.
          </p>
          {error && <div className="alert" role="alert">{error}</div>}
          <label className="label">
            Email
            <input
              className="input"
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          <label className="label">
            Password
            <input
              className="input"
              type="password"
              required
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <div className="form-actions">
            <button className="btn btn-primary btn-block" type="submit">
              Sign in
            </button>
          </div>
          <p className="muted" style={{ marginBottom: 0 }}>
            New here? <Link to="/register">Create an account</Link>
          </p>
        </form>
        {/* <div className="panel" style={{ marginTop: "1rem" }}>
          <h3>Sample accounts</h3>
          <p className="muted" style={{ fontSize: "0.9rem" }}>
            For local demo access — click to fill credentials.
          </p>
          <ul className="stack" style={{ listStyle: "none", padding: 0, margin: 0 }}>
            {SAMPLE_ACCOUNTS.map((a) => (
              <li key={a.role}>
                <button
                  type="button"
                  className="btn btn-sm btn-ghost btn-block"
                  onClick={() => {
                    setEmail(a.email);
                    setPassword(a.password);
                  }}
                >
                  {a.role}: {a.email}
                </button>
              </li>
            ))}
          </ul>
        </div> */}
      </div>
    </section>
  );
}
