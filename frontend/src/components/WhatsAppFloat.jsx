import { SITE } from "../constants/site";

const waHref = `https://wa.me/${SITE.phone.replace(/\D/g, "")}`;

export default function WhatsAppFloat() {
  return (
    <a
      href={waHref}
      target="_blank"
      rel="noopener noreferrer"
      className="whatsapp-float"
      aria-label={`Contact us on WhatsApp at ${SITE.phone}`}
    >
      <i className="fab fa-whatsapp" aria-hidden="true" />
    </a>
  );
}
