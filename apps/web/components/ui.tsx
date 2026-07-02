import Link from "next/link";
import { CSSProperties, ReactNode } from "react";

type ButtonProps = {
  href?: string;
  children: ReactNode;
  variant?: "primary" | "secondary" | "ghost";
};

const buttonStyles: Record<NonNullable<ButtonProps["variant"]>, CSSProperties> = {
  primary: { background: "var(--primary)", color: "white" },
  secondary: { background: "transparent", color: "var(--text)", border: "1px solid var(--border)" },
  ghost: { background: "transparent", color: "var(--primary)" },
};

export function Button({ href, children, variant = "primary" }: ButtonProps) {
  const style: CSSProperties = {
    ...buttonStyles[variant],
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    gap: "0.5rem",
    padding: "0.9rem 1.2rem",
    borderRadius: "999px",
    fontWeight: 700,
  };

  if (href) {
    return (
      <Link href={href} style={style}>
        {children}
      </Link>
    );
  }

  return <button style={style}>{children}</button>;
}

export function Section({
  title,
  eyebrow,
  description,
  children,
}: {
  title: string;
  eyebrow?: string;
  description?: string;
  children: ReactNode;
}) {
  return (
    <section style={{ padding: "4rem 0" }}>
      <div className="container">
        {(eyebrow || description) && (
          <div style={{ marginBottom: "1.5rem", maxWidth: "52rem" }}>
            {eyebrow ? <div className="pill">{eyebrow}</div> : null}
            <h2 style={{ fontSize: "clamp(2rem, 4vw, 3rem)", margin: "1rem 0 0.5rem" }}>{title}</h2>
            {description ? <p style={{ color: "var(--text-muted)", fontSize: "1.05rem", lineHeight: 1.7 }}>{description}</p> : null}
          </div>
        )}
        {children}
      </div>
    </section>
  );
}

export function InfoCard({ title, description, meta }: { title: string; description: string; meta?: string }) {
  return (
    <article className="card" style={{ padding: "1.5rem" }}>
      <h3 style={{ marginTop: 0 }}>{title}</h3>
      <p style={{ color: "var(--text-muted)", lineHeight: 1.7 }}>{description}</p>
      {meta ? <div className="pill">{meta}</div> : null}
    </article>
  );
}
