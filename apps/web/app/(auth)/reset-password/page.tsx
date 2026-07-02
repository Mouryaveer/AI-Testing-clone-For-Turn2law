import { Button } from "../../../components/ui";

export default function ResetPasswordPage() {
  return (
    <main className="container" style={{ padding: "4rem 0" }}>
      <div className="card" style={{ padding: "2rem", maxWidth: "520px", margin: "0 auto" }}>
        <h1>Reset password</h1>
        <input placeholder="Email address" style={{ width: "100%", marginTop: "1rem", padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }} />
        <div style={{ marginTop: "1rem" }}>
          <Button>Send reset link</Button>
        </div>
      </div>
    </main>
  );
}
