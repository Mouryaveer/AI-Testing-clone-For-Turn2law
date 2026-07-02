"use client";

import { FormEvent, useState } from "react";
import { InfoCard, Section } from "../../../components/ui";

type LawyerMatch = {
  lawyer_profile_id: string;
  name: string;
  city: string | null;
  practice_areas: string[];
  years_of_experience: number;
  rating_average: number;
  consultation_modes: string[];
  pricing_band: string | null;
  score: number;
  reasons: string[];
};

export default function ConsultPage() {
  const [description, setDescription] = useState("");
  const [city, setCity] = useState("");
  const [urgency, setUrgency] = useState("normal");
  const [matches, setMatches] = useState<LawyerMatch[]>([]);
  const [status, setStatus] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function submitCase(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setStatus(null);
    setMatches([]);
    try {
      const response = await fetch("/api/v1/cases", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ description, city: city || undefined, urgency }),
      });
      const payload = await response.json();
      if (!response.ok || !payload.success) {
        throw new Error(payload.error || "Unable to submit case");
      }
      setMatches(payload.data.matches || []);
      setStatus(`Case submitted. ${payload.data.matches?.length || 0} lawyer matches found.`);
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Unable to submit case");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main>
      <Section title="Describe your legal issue" eyebrow="Consult workflow" description="Users share case details, we classify the matter, and surface ranked lawyer matches with clear reasons.">
        <div style={{ display: "grid", gap: "1.5rem", gridTemplateColumns: "1.2fr 0.8fr" }}>
          <form className="card" style={{ padding: "1.5rem" }} onSubmit={submitCase}>
            <label htmlFor="case" style={{ display: "block", marginBottom: "0.75rem", fontWeight: 700 }}>
              Case description
            </label>
            <textarea id="case" rows={8} required value={description} onChange={(event) => setDescription(event.target.value)} placeholder="Tell us what happened, where it happened, and what help you need." style={{ width: "100%", borderRadius: "var(--radius-md)", border: "1px solid var(--border)", padding: "1rem", background: "var(--surface)" }} />
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.75rem", marginTop: "0.75rem" }}>
              <input value={city} onChange={(event) => setCity(event.target.value)} placeholder="City" style={{ borderRadius: "var(--radius-md)", border: "1px solid var(--border)", padding: "0.85rem", background: "var(--surface)" }} />
              <select value={urgency} onChange={(event) => setUrgency(event.target.value)} style={{ borderRadius: "var(--radius-md)", border: "1px solid var(--border)", padding: "0.85rem", background: "var(--surface)" }}>
                <option value="normal">Normal</option>
                <option value="urgent">Urgent</option>
                <option value="critical">Critical</option>
              </select>
            </div>
            <div style={{ display: "flex", justifyContent: "space-between", marginTop: "1rem", color: "var(--text-muted)" }}>
              <span>Optional: city, urgency, consultation preference</span>
              <button disabled={isSubmitting} style={{ background: "var(--primary)", color: "white", border: 0, borderRadius: "999px", padding: "0.9rem 1.2rem", fontWeight: 700 }}>
                {isSubmitting ? "Submitting..." : "Submit intake"}
              </button>
            </div>
            {status ? <p style={{ color: "var(--text-muted)", marginBottom: 0 }}>{status}</p> : null}
          </form>
          <div style={{ display: "grid", gap: "1rem" }}>
            {matches.length ? (
              matches.map((match, index) => (
                <article key={match.lawyer_profile_id} className="card" style={{ padding: "1.25rem" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", gap: "1rem" }}>
                    <h3 style={{ margin: 0 }}>{index + 1}. {match.name}</h3>
                    <strong>{Math.round(match.score)}%</strong>
                  </div>
                  <p style={{ color: "var(--text-muted)", lineHeight: 1.6 }}>
                    {match.city || "India"} · {match.years_of_experience} yrs · {match.rating_average.toFixed(1)}/5 · {match.pricing_band || "standard"}
                  </p>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "0.4rem" }}>
                    {match.practice_areas.map((area) => <span className="pill" key={area}>{area}</span>)}
                  </div>
                  <ul style={{ color: "var(--text-muted)", lineHeight: 1.6, paddingLeft: "1.2rem" }}>
                    {match.reasons.map((reason) => <li key={reason}>{reason}</li>)}
                  </ul>
                </article>
              ))
            ) : (
              <>
                <InfoCard title="1. Submit" description="Free-form intake captures issue details and context." />
                <InfoCard title="2. Match" description="Scoring combines specialization, locality, experience, and availability." />
                <InfoCard title="3. Connect" description="Users can message or book consults from the shortlist." />
                <InfoCard title="4. Resolve" description="Case-linked conversations and follow-up workflows stay in one place." />
              </>
            )}
          </div>
        </div>
      </Section>
    </main>
  );
}
