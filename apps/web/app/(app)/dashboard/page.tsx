export default function DashboardPage() {
  return (
    <main className="container" style={{ padding: "4rem 0" }}>
      <div className="card" style={{ padding: "2rem" }}>
        <h1>User dashboard</h1>
        <p style={{ color: "var(--text-muted)" }}>Upcoming consults, active cases, saved chats, and document drafts will surface here.</p>
      </div>
    </main>
  );
}
