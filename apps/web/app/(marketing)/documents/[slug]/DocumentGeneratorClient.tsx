"use client";

import { FormEvent, useMemo, useState } from "react";
import { DocumentTemplateMeta } from "../../../../lib/content";

type GenerationResult = {
  title: string;
  downloadUrl: string | null;
  renderedHtml: string;
};

function initialValues(template: DocumentTemplateMeta) {
  return Object.fromEntries(template.fields.map((field) => [field.name, field.defaultValue || ""]));
}

export function DocumentGeneratorClient({ template }: { template: DocumentTemplateMeta }) {
  const [values, setValues] = useState<Record<string, string>>(() => initialValues(template));
  const [result, setResult] = useState<GenerationResult | null>(null);
  const [status, setStatus] = useState<"idle" | "loading" | "error">("idle");
  const [error, setError] = useState("");

  const requiredFields = useMemo(
    () => template.fields.filter((field) => !field.defaultValue).map((field) => field.name),
    [template.fields]
  );
  const canGenerate = requiredFields.every((name) => values[name]?.trim()) && status !== "loading";

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStatus("loading");
    setError("");
    setResult(null);

    try {
      const response = await fetch("/api/documents/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          template_slug: template.slug,
          input_json: values,
        }),
      });
      const payload = await response.json();

      if (!response.ok || !payload.success) {
        throw new Error(payload.error || "Unable to generate document.");
      }

      setResult({
        title: payload.data?.document?.title || template.title,
        downloadUrl: payload.data?.document?.download_url || null,
        renderedHtml: payload.data?.document?.rendered_html || "",
      });
      setStatus("idle");
    } catch (err: unknown) {
      setStatus("error");
      setError(err instanceof Error ? err.message : "Unable to generate document.");
    }
  }

  return (
    <>
      <style>{`
        .generator-wrap {
          width: min(calc(100% - 2rem), 1600px);
          margin: 0 auto;
          padding: clamp(2rem, 4vw, 4rem) 0;
          font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif;
        }
        .generator-title {
          font-size: clamp(2.4rem, 5vw, 4.4rem);
          line-height: 1;
          letter-spacing: 0;
          margin: 0 0 2rem;
        }
        .generator-grid {
          display: grid;
          grid-template-columns: minmax(300px, 530px) 1fr;
          gap: 1.8rem;
          align-items: stretch;
        }
        .generator-panel {
          border: 1px solid rgba(31, 41, 55, 0.18);
          border-radius: 24px;
          background: rgba(255, 255, 255, 0.9);
          padding: clamp(1.4rem, 2.8vw, 2.4rem);
        }
        .generator-form {
          display: grid;
          gap: 1.25rem;
        }
        .generator-field {
          display: grid;
          gap: 0.55rem;
        }
        .generator-field label {
          font-size: 1rem;
          font-weight: 700;
          color: #070707;
        }
        .generator-field input,
        .generator-field textarea {
          width: 100%;
          border: 1px solid rgba(31, 41, 55, 0.08);
          border-radius: 14px;
          background: #fff;
          min-height: 52px;
          padding: 0.9rem 1rem;
          outline: none;
          transition: border-color 140ms ease, box-shadow 140ms ease;
        }
        .generator-field textarea {
          min-height: 118px;
          resize: vertical;
        }
        .generator-field input:focus,
        .generator-field textarea:focus {
          border-color: #e5ad36;
          box-shadow: 0 0 0 4px rgba(229, 173, 54, 0.14);
        }
        .generator-submit {
          border: 0;
          border-radius: 14px;
          min-height: 58px;
          background: #edba42;
          color: white;
          font-weight: 800;
          cursor: pointer;
          transition: transform 120ms ease, background 120ms ease;
        }
        .generator-submit:hover:not(:disabled) {
          background: #dca832;
          transform: translateY(-1px);
        }
        .generator-submit:disabled {
          opacity: 0.55;
          cursor: not-allowed;
        }
        .preview-panel {
          min-height: 700px;
          display: flex;
          flex-direction: column;
        }
        .preview-empty {
          flex: 1;
          border: 1px dashed rgba(31, 41, 55, 0.25);
          border-radius: 12px;
          display: grid;
          place-items: center;
          color: #293241;
          text-align: center;
          padding: 2rem;
        }
        .preview-document {
          flex: 1;
          overflow: auto;
          border: 1px solid rgba(31, 41, 55, 0.12);
          border-radius: 12px;
          background: white;
          padding: clamp(1.25rem, 3vw, 2rem);
          line-height: 1.65;
        }
        .preview-document h1 {
          margin-top: 0;
          font-size: 2rem;
        }
        .preview-actions {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 1rem;
          margin-bottom: 1rem;
          flex-wrap: wrap;
        }
        .download-link {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          min-height: 42px;
          padding: 0.7rem 1rem;
          border-radius: 999px;
          background: #173f3a;
          color: white;
          font-weight: 800;
        }
        .generator-error {
          border: 1px solid rgba(185, 28, 28, 0.24);
          color: #991b1b;
          background: #fff1f2;
          border-radius: 12px;
          padding: 0.85rem 1rem;
          line-height: 1.5;
        }
        @media (max-width: 980px) {
          .generator-grid { grid-template-columns: 1fr; }
          .preview-panel { min-height: 520px; }
        }
      `}</style>

      <main className="generator-wrap">
        <h1 className="generator-title">{template.shortTitle}</h1>
        <div className="generator-grid">
          <section className="generator-panel">
            <form className="generator-form" onSubmit={handleSubmit}>
              {template.fields.map((field) => (
                <div className="generator-field" key={field.name}>
                  <label htmlFor={field.name}>{field.label}</label>
                  {field.type === "textarea" ? (
                    <textarea
                      id={field.name}
                      placeholder={field.placeholder}
                      value={values[field.name] || ""}
                      onChange={(event) => setValues((current) => ({ ...current, [field.name]: event.target.value }))}
                    />
                  ) : (
                    <input
                      id={field.name}
                      type={field.type || "text"}
                      placeholder={field.placeholder}
                      value={values[field.name] || ""}
                      onChange={(event) => setValues((current) => ({ ...current, [field.name]: event.target.value }))}
                    />
                  )}
                </div>
              ))}

              {status === "error" ? <div className="generator-error">{error}</div> : null}

              <button className="generator-submit" type="submit" disabled={!canGenerate}>
                {status === "loading" ? "Generating..." : `Generate ${template.shortTitle.replace(" Generator", "")}`}
              </button>
            </form>
          </section>

          <section className="generator-panel preview-panel">
            {result ? (
              <>
                <div className="preview-actions">
                  <div>
                    <div style={{ fontWeight: 800 }}>{result.title}</div>
                    <div style={{ color: "#68717c", fontSize: "0.92rem" }}>Generated document preview</div>
                  </div>
                  {result.downloadUrl ? (
                    <a className="download-link" href={result.downloadUrl} target="_blank" rel="noreferrer">
                      Download PDF
                    </a>
                  ) : null}
                </div>
                <div className="preview-document" dangerouslySetInnerHTML={{ __html: result.renderedHtml }} />
              </>
            ) : (
              <div className="preview-empty">
                <div>
                  <svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                    <path d="M7 3h7l4 4v14H7z" />
                    <path d="M14 3v5h5" />
                    <path d="M9 13h6M9 17h4" />
                  </svg>
                  <p style={{ margin: "0.9rem 0 0", fontSize: "1.05rem" }}>
                    {status === "loading" ? "Generating your document..." : "Your generated document will appear here."}
                  </p>
                </div>
              </div>
            )}
          </section>
        </div>
      </main>
    </>
  );
}
