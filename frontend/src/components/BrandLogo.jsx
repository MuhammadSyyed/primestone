import logo from "../assets/primestone-logo.png";
import { SITE } from "../constants/site";

/**
 * PrimeStone brand mark — white-on-black artwork.
 * Use on dark surfaces by default; light surfaces keep the black plate.
 */
export default function BrandLogo({
  variant = "header",
  className = "",
  alt = SITE.name,
}) {
  return (
    <img
      src={logo}
      alt={alt}
      className={`brand-logo brand-logo-${variant}${className ? ` ${className}` : ""}`}
      decoding="async"
    />
  );
}
