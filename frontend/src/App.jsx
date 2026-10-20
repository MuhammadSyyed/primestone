import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import Header from "./components/Header";
import Footer from "./components/Footer";
import WhatsAppFloat from "./components/WhatsAppFloat";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import Home from "./pages/Home";
import Properties from "./pages/Properties";
import PropertyDetail from "./pages/PropertyDetail";
import Valuations from "./pages/Valuations";
import Selling from "./pages/Selling";
import Contact from "./pages/Contact";
import Alerts from "./pages/Alerts";
import Login from "./pages/Login";
import Register from "./pages/Register";
import AdminDashboard from "./pages/dashboards/AdminDashboard";
import AgentDashboard from "./pages/dashboards/AgentDashboard";
import BuyerDashboard from "./pages/dashboards/BuyerDashboard";
import LandlordDashboard from "./pages/dashboards/LandlordDashboard";
import PartnerDashboard from "./pages/dashboards/PartnerDashboard";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div className="app-shell">
          <Header />
          <main className="main">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/properties" element={<Properties />} />
              <Route path="/properties/:reference" element={<PropertyDetail />} />
              <Route path="/valuations" element={<Valuations />} />
              <Route path="/selling" element={<Selling />} />
              <Route path="/contact" element={<Contact />} />
              <Route path="/alerts" element={<Alerts />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route
                path="/dashboard/admin"
                element={
                  <ProtectedRoute roles={["admin"]}>
                    <AdminDashboard />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/dashboard/agent"
                element={
                  <ProtectedRoute roles={["agent", "admin"]}>
                    <AgentDashboard />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/dashboard/buyer"
                element={
                  <ProtectedRoute roles={["buyer"]}>
                    <BuyerDashboard />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/dashboard/landlord"
                element={
                  <ProtectedRoute roles={["landlord"]}>
                    <LandlordDashboard />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/dashboard/partner"
                element={
                  <ProtectedRoute roles={["partner"]}>
                    <PartnerDashboard />
                  </ProtectedRoute>
                }
              />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
          <Footer />
          <WhatsAppFloat />
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}
