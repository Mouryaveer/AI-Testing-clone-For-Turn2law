import { InfoCard, Section, Button } from "../../components/ui";

export default function HomePage() {
  return (
    <main>
      <section style={{ padding: "5rem 0 3rem" }}>
        <div className="container" style={{ display: "grid", gap: "2rem", gridTemplateColumns: "1.3fr 1fr", alignItems: "center" }}>
          <div>
            <div className="pill">Indian legal workflows, designed for clarity</div>
            <h1 style={{ fontSize: "clamp(3rem, 7vw, 5rem)", lineHeight: 1.02, margin: "1rem 0" }}>
              Legal help that feels guided, not overwhelming.
            </h1>
            <p style={{ color: "var(--text-muted)", fontSize: "1.1rem", lineHeight: 1.8, maxWidth: "46rem" }}>
              NyaySetu blends lawyer discovery, AI legal guidance, structured navigation, and document drafting into one calm product experience for Indian users.
            </p>
            <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap", marginTop: "1.5rem" }}>
              <Button href="/consult">Find a lawyer</Button>
              <Button href="/lawgpt" variant="secondary">Try AI Chat</Button>
            </div>
          </div>
          <div className="card" style={{ padding: "1.5rem", background: "linear-gradient(180deg, color-mix(in srgb, var(--surface) 95%, white), var(--surface-strong))" }}>
            <p className="pill">Secure, role-aware, production-minded</p>
            <div style={{ display: "grid", gap: "1rem", marginTop: "1rem" }}>
              <InfoCard title="Lawyer Matchmaking" description="Ranked matches based on specialization, city, verification, and consultation fit." />
              <InfoCard title="AI Legal Guidance" description="Threaded legal chat and structured navigation with India-specific guardrails." />
              <InfoCard title="Document Drafting" description="Template-driven drafting, previews, export hooks, and revision workflows." />
            </div>
          </div>
        </div>
      </section>
      <Section title="Three strong pillars" eyebrow="Platform architecture" description="The foundation mirrors the product shape from your notes, while keeping the branding, copy, and design language original.">
        <div style={{ display: "grid", gap: "1.25rem", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))" }}>
          <InfoCard title="Consult" description="Case intake, classification, lawyer scoring, and message-first conversion." meta="Match pipeline" />
          <InfoCard title="LawGPT" description="Persistent threads, suggested prompts, streaming UX, and moderation-aware assistant flows." meta="AI orchestration" />
          <InfoCard title="Documents" description="Schema-driven forms, draft persistence, preview rendering, and export-ready workflows." meta="Template engine" />
        </div>
      </Section>
      <Section title="Trust-building surfaces" eyebrow="Homepage modules" description="FAQ, testimonial, and lead-capture sections are scaffolded into the information architecture for the next pass.">
        <div className="card" style={{ padding: "2rem" }}>
          <p style={{ lineHeight: 1.8, color: "var(--text-muted)" }}>
            This first phase focuses on the shell, design system, route map, and backend contract layer. The next phase will wire real forms, API calls, sessions, and seeded demo data into these surfaces.
          </p>
        </div>
      </Section>
    </main>
  );
}
