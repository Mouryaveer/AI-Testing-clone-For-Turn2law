"use client";

import { FormEvent, useState } from "react";
import { InfoCard, Section } from "../../../components/ui";

type NavigatorResult = {
  issue_summary?: string;
  location?: string | null;
  authorities?: string[];
  sections?: string[];
  checklist?: string[];
};

export default function NavigatorPage() {
  const [issue, setIssue] = useState("");
  const [location, setLocation] = useState("");
  const [result, setResult] = useState<NavigatorResult | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function analyzeIssue(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setStatus(null);
    setResult(null);
    try {
      const response = await fetch("/api/v1/navigator/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ issue_text: issue, location_text: location || undefined }),
      });
      const payload = await response.json();
      if (!response.ok || !payload.success) {
        throw new Error(payload.error || "Unable to analyze issue");
      }
      setResult(payload.data);
      setStatus("Navigator analysis complete.");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Unable to analyze issue");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main>
      <Section title="Legal Navigator" eyebrow="Structured AI workflow" description="Issue intake, location-aware routing, legal references, checklists, and authority guidance are all designed around a structured JSON output.">
        <div style={{ display: "grid", gap: "1.5rem", gridTemplateColumns: "1fr 1fr" }}>
          <form className="card" style={{ padding: "1.5rem" }} onSubmit={analyzeIssue}>
            <label htmlFor="issue" style={{ display: "block", marginBottom: "0.75rem", fontWeight: 700 }}>
              What legal problem are you facing?
            </label>
            <textarea id="issue" rows={8} required maxLength={2000} value={issue} onChange={(event) => setIssue(event.target.value)} placeholder="Explain your issue, what has happened so far, and your city or district if relevant." style={{ width: "100%", borderRadius: "var(--radius-md)", border: "1px solid var(--border)", padding: "1rem", background: "var(--surface)" }} />
            <input value={location} onChange={(event) => setLocation(event.target.value)} placeholder="City or district" style={{ width: "100%", marginTop: "0.75rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)", padding: "0.85rem", background: "var(--surface)" }} />
            <div style={{ display: "flex", justifyContent: "space-between", marginTop: "0.75rem", color: "var(--text-muted)" }}>
              <span>Examples: tenant dispute, consumer complaint, employment issue</span>
              <span>{issue.length} / 2000</span>
            </div>
            <button disabled={isSubmitting} style={{ marginTop: "1rem", background: "var(--primary)", color: "white", border: 0, borderRadius: "999px", padding: "0.9rem 1.2rem", fontWeight: 700 }}>
              {isSubmitting ? "Analyzing..." : "Analyze issue"}
            </button>
            {status ? <p style={{ color: "var(--text-muted)", marginBottom: 0 }}>{status}</p> : null}
          </form>
          <div style={{ display: "grid", gap: "1rem" }}>
            {result ? (
              <>
                <InfoCard title="Issue Summary" description={result.issue_summary || "Summary unavailable."} meta={result.location || "India"} />
                <InfoCard title="Authorities" description={(result.authorities || []).length ? (result.authorities || []).join(", ") : "Relevant authority details will appear when available."} />
                <InfoCard title="Legal Notes" description={(result.sections || []).length ? (result.sections || []).join(", ") : "No specific statutory sections were identified by the current analyzer."} />
                <article className="card" style={{ padding: "1.5rem" }}>
                  <h3 style={{ marginTop: 0 }}>Checklist</h3>
                  {(result.checklist || []).length ? (
                    <ul style={{ color: "var(--text-muted)", lineHeight: 1.7, paddingLeft: "1.2rem" }}>
                      {(result.checklist || []).map((item) => <li key={item}>{item}</li>)}
                    </ul>
                  ) : (
                    <p style={{ color: "var(--text-muted)", lineHeight: 1.7 }}>Checklist items will appear here as the navigator pipeline is expanded.</p>
                  )}
                </article>
              </>
            ) : (
              <>
                <InfoCard title="Classification" description="Issue taxonomy, extracted entities, urgency, and confidence." />
                <InfoCard title="Authorities" description="Office to approach, address, map link, and contact channels." />
                <InfoCard title="Guidance" description="Rights, limitations, documents, costs, and do's and don'ts." />
              </>
            )}
          </div>
        </div>
      </Section>
    </main>
  );
}
