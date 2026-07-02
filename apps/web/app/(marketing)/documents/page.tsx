import Link from "next/link";
import { documentTemplates } from "../../../lib/content";

const accentStyles = {
  gold: { bg: "#fff7df", border: "#ead9a7", color: "#b7791f" },
  green: { bg: "#edf8ef", border: "#c9e8d0", color: "#207044" },
  blue: { bg: "#eef6ff", border: "#cfe4ff", color: "#2266a8" },
  teal: { bg: "#eaf8f5", border: "#cae9e1", color: "#1f6f61" },
  rose: { bg: "#fff0f1", border: "#f3cbd0", color: "#a83d4a" },
} as const;

function TemplateIcon({ accent }: { accent: keyof typeof accentStyles }) {
  const colors = accentStyles[accent];
  return (
    <div
      aria-hidden="true"
      style={{
        width: 68,
        height: 68,
        borderRadius: 18,
        display: "grid",
        placeItems: "center",
        background: colors.bg,
        border: `1px solid ${colors.border}`,
        color: "#303733",
      }}
    >
      <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
        <path d="M7 3h7l4 4v14H7z" />
        <path d="M14 3v5h5" />
        <path d="M9 12h6M9 16h6M9 8h2" />
      </svg>
    </div>
  );
}

export default function DocumentsPage() {
  return (
    <main
      style={{
        minHeight: "calc(100vh - 80px)",
        fontFamily: "Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
        backgroundColor: "#fafafa",
        backgroundImage:
          "linear-gradient(rgba(20, 28, 35, 0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(20, 28, 35, 0.045) 1px, transparent 1px)",
        backgroundSize: "36px 36px",
      }}
    >
      <style>{`
        .document-shell {
          width: min(calc(100% - 2rem), 1580px);
          margin: 0 auto;
          padding: clamp(2rem, 5vw, 4.5rem) 0 5rem;
        }
        .document-kicker {
          display: flex;
          justify-content: center;
          gap: clamp(0.8rem, 3vw, 3rem);
          color: #5d646f;
          font-size: 0.95rem;
          margin: 2.2rem 0 6rem;
          flex-wrap: wrap;
        }
        .document-kicker span {
          display: inline-flex;
          align-items: center;
          gap: 0.55rem;
          white-space: nowrap;
        }
        .template-grid {
          display: grid;
          grid-template-columns: repeat(3, minmax(260px, 1fr));
          gap: 2.35rem;
        }
        .template-card {
          min-height: 545px;
          padding: clamp(1.6rem, 4vw, 4.8rem);
          border: 1px solid rgba(31, 41, 55, 0.17);
          border-radius: 28px;
          background: rgba(255, 255, 255, 0.86);
          box-shadow: 0 14px 36px rgba(15, 23, 42, 0.06);
          display: flex;
          flex-direction: column;
          justify-content: center;
          transition: transform 160ms ease, box-shadow 160ms ease, border-color 160ms ease;
        }
        .template-card:hover {
          transform: translateY(-4px);
          box-shadow: 0 24px 54px rgba(15, 23, 42, 0.11);
          border-color: rgba(31, 41, 55, 0.28);
        }
        .template-card h2 {
          font-size: clamp(1.7rem, 2.4vw, 2.15rem);
          line-height: 1.2;
          letter-spacing: 0;
          margin: 2.8rem 0 1.1rem;
        }
        .template-card p {
          color: #626972;
          font-size: 1.08rem;
          line-height: 1.55;
          max-width: 22rem;
          margin: 0;
        }
        .template-tags {
          display: flex;
          gap: 0.6rem;
          flex-wrap: wrap;
          padding-top: 1.9rem;
          margin-top: 3.8rem;
          border-top: 1px solid rgba(31, 41, 55, 0.12);
        }
        .template-tags span {
          padding: 0.55rem 0.9rem;
          border: 1px solid rgba(31, 41, 55, 0.14);
          border-radius: 999px;
          background: #f4f4f3;
          color: #61666d;
          font-size: 0.78rem;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: 0.04em;
        }
        @media (max-width: 980px) {
          .template-grid { grid-template-columns: 1fr; gap: 1.25rem; }
          .template-card { min-height: 360px; }
          .document-kicker { margin-bottom: 2.5rem; }
        }
      `}</style>

      <section className="document-shell">
        <div style={{ textAlign: "center", maxWidth: 780, margin: "0 auto" }}>
          <div style={{ color: "#c58a17", fontWeight: 700, marginBottom: "0.9rem" }}>Document Drafting</div>
          <h1 style={{ fontSize: "clamp(2.4rem, 5vw, 4.6rem)", lineHeight: 1.05, margin: 0, letterSpacing: 0 }}>
            Generate ready-to-review legal documents without overhead.
          </h1>
        </div>

        <div className="document-kicker">
          <span>Bank-Grade Security</span>
          <span>Instant Generation</span>
          <span>Standardized Formats</span>
        </div>

        <div className="template-grid">
          {documentTemplates.map((template) => (
            <Link key={template.slug} href={`/documents/${template.slug}`} className="template-card">
              <TemplateIcon accent={template.accent} />
              <h2>{template.title}</h2>
              <p>{template.description}</p>
              <div className="template-tags">
                {template.tags.map((tag) => (
                  <span key={tag}>{tag}</span>
                ))}
              </div>
            </Link>
          ))}
        </div>
      </section>
    </main>
  );
}
