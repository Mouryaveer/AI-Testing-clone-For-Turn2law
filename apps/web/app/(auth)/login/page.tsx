import { Button } from "../../../components/ui";

export default function LoginPage() {
  return (
    <main className="container" style={{ padding: "4rem 0" }}>
      <div className="card" style={{ padding: "2rem", maxWidth: "520px", margin: "0 auto" }}>
        <h1>Log in</h1>
        <p style={{ color: "var(--text-muted)" }}>Email/password, Google OAuth, and magic link will all land in this shell.</p>
        <div style={{ display: "grid", gap: "0.75rem", marginTop: "1rem" }}>
          <input placeholder="Email address" style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }} />
          <input placeholder="Password" type="password" style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }} />
          <Button>Continue</Button>
          <Button variant="secondary">Continue with Google</Button>
          <Button variant="ghost">Send magic link</Button>
        </div>
      </div>
    </main>
  );
}
