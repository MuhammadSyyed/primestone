export const SITE = {
  name: "PrimeStone Property Solutions",
  shortName: "PrimeStone",
  tagline: "North Manchester's Most Accommodating Estate Agent",
  address: "39 Bury New Road, Prestwich, Manchester, M25 9JY",
  phone: "0161 798 8000",
  email: "enquiries@primestone.local",
  established: 1952,
  associateOffices: ["Middleton", "Blackley", "Crumpsall"],
  ombudsman: "The Property Ombudsman (D7641)",
  cmp: "CMP (CMP003595)",
  colors: {
    navy: "#0A1628",
    navyDeep: "#06101C",
    navySoft: "#132337",
    navyMuted: "#1E334D",
    white: "#FFFFFF",
    offWhite: "#F5F7FA",
    muted: "#6B7C93",
    accent: "#C9A227",
    border: "#D8E0EA",
  },
};

export const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

export const PROPERTY_TYPES = [
  "All",
  "Residential",
  "House",
  "Detached",
  "Semi-Detached",
  "Terraced",
  "Flat/Apartment",
  "Maisonette",
  "Bungalow",
  "Studio",
  "Land",
  "Commercial",
];

export const LISTING_TYPES = [
  { value: "", label: "Sale or Rent" },
  { value: "sale", label: "For Sale" },
  { value: "rent", label: "For Rent" },
];

export const TENURE_OPTIONS = ["", "freehold", "leasehold", "share of freehold"];
export const FURNISHING_OPTIONS = ["", "furnished", "part-furnished", "unfurnished"];
export const EPC_RATINGS = ["", "A", "B", "C", "D", "E", "F", "G"];
export const COUNCIL_TAX_BANDS = ["", "A", "B", "C", "D", "E", "F", "G", "H"];
export const RADIUS_OPTIONS = [
  { value: "", label: "Any distance" },
  { value: "1", label: "1 mile" },
  { value: "3", label: "3 miles" },
  { value: "5", label: "5 miles" },
  { value: "10", label: "10 miles" },
  { value: "20", label: "20 miles" },
];

export const FEATURE_FILTERS = [
  { key: "garden", label: "Garden" },
  { key: "parking", label: "Parking" },
  { key: "garage", label: "Garage" },
  { key: "balcony", label: "Balcony" },
  { key: "ensuite", label: "Ensuite" },
  { key: "conservatory", label: "Conservatory" },
  { key: "utility_room", label: "Utility room" },
  { key: "home_office", label: "Home office" },
  { key: "fireplace", label: "Fireplace" },
  { key: "double_glazing", label: "Double glazing" },
  { key: "solar_panels", label: "Solar panels" },
  { key: "ev_charging", label: "EV charging" },
];

export const SAMPLE_ACCOUNTS = [
  { role: "admin", email: "admin@example.com", password: "Admin123!" },
  { role: "agent", email: "agent@example.com", password: "Agent123!" },
  { role: "buyer", email: "buyer@example.com", password: "Buyer123!" },
  { role: "landlord", email: "landlord@example.com", password: "Landlord123!" },
  { role: "partner", email: "partner@example.com", password: "Partner123!" },
];

export const DASHBOARD_PATH = {
  admin: "/dashboard/admin",
  agent: "/dashboard/agent",
  buyer: "/dashboard/buyer",
  landlord: "/dashboard/landlord",
  partner: "/dashboard/partner",
};

export const LEAD_STATUSES = ["new", "contacted", "viewing", "application", "completed", "closed"];
export const VIEWING_STATUSES = ["requested", "accepted", "rejected", "rescheduled", "completed"];
export const APP_STATUSES = ["submitted", "under_review", "accepted", "rejected", "withdrawn"];
export const MAINT_STATUSES = [
  "reported",
  "assigned",
  "contractor_contacted",
  "in_progress",
  "completed",
];
