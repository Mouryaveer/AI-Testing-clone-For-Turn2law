import Link from "next/link";
import { ReactNode } from "react";
import { Button } from "./ui";

const navItems = [
  { href: "/", label: "Home" },
  { href: "/consult", label: "Consult" },
  { href: "/lawgpt", label: "AI Chat" },
  { href: "/legal-navigator", label: "Navigator" },
  { href: "/documents", label: "Document Drafting" },
  { href: "/services", label: "Services" },
];

export function SiteShell({ children }: { children: ReactNode }) {
  return (
    <div className="shell">
      <header style={{ position: "sticky", top: 0, zIndex: 50, backdropFilter: "blur(18px)", background: "color-mix(in srgb, var(--background) 82%, transparent)" }}>
        <div className="container" style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "1rem 0", gap: "1rem" }}>
          <Link href="/" style={{ fontWeight: 800, letterSpacing: "0.04em", fontSize: "1.1rem" }}>
            NyaySetu
          </Link>
          <nav style={{ display: "flex", gap: "1rem", flexWrap: "wrap", alignItems: "center" }}>
            {navItems.map((item) => (
              <Link key={item.href} href={item.href} style={{ color: "var(--text-muted)" }}>
                {item.label}
              </Link>
            ))}
          </nav>
          <div style={{ display: "flex", gap: "0.75rem", alignItems: "center" }}>
            <Button href="/login" variant="ghost">Log in</Button>
            <Button href="/signup">Get started</Button>
          </div>
        </div>
      </header>
      {children}
      <footer style={{ padding: "2.5rem 0 4rem" }}>
        <div className="container card" style={{ padding: "2rem" }}>
          <div style={{ display: "grid", gap: "1.25rem", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))" }}>
            <div>
              <h3 style={{ marginTop: 0 }}>NyaySetu</h3>
              <p style={{ color: "var(--text-muted)", lineHeight: 1.7 }}>
                Original Indian legal-tech platform scaffold for lawyer matching, guided legal AI, and document drafting.
              </p>
            </div>
            <div>
              <h4>Product</h4>
              <p><Link href="/consult">Consult</Link></p>
              <p><Link href="/lawgpt">AI Chat</Link></p>
              <p><Link href="/legal-navigator">Navigator</Link></p>
            </div>
            <div>
              <h4>Legal</h4>
              <p><Link href="/privacy-policy">Privacy Policy</Link></p>
              <p><Link href="/terms-of-service">Terms of Service</Link></p>
            </div>
            <div>
              <h4>Contact</h4>
              <p style={{ color: "var(--text-muted)" }}>help@nyaysetu.example</p>
              <p style={{ color: "var(--text-muted)" }}>Bengaluru, India</p>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
