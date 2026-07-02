import { Button } from "../../../components/ui";

export default function SignupPage() {
  return (
    <main className="container" style={{ padding: "4rem 0" }}>
      <div className="card" style={{ padding: "2rem", maxWidth: "680px", margin: "0 auto" }}>
        <h1>Create account</h1>
        <div style={{ display: "grid", gap: "0.75rem", gridTemplateColumns: "1fr 1fr", marginTop: "1rem" }}>
          <select style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }}>
            <option>User</option>
            <option>Lawyer</option>
          </select>
          <input placeholder="Full name" style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }} />
          <input placeholder="Email" style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }} />
          <input placeholder="Password" type="password" style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }} />
          <input defaultValue="+91" aria-label="Country code" style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }} />
          <input placeholder="Mobile number" style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)" }} />
          <input placeholder="City" style={{ padding: "0.9rem 1rem", borderRadius: "var(--radius-md)", border: "1px solid var(--border)", gridColumn: "1 / -1" }} />
          <Button>Sign up</Button>
        </div>
      </div>
    </main>
  );
}
