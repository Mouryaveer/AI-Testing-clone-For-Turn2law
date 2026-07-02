type Params = {
  params: Promise<{ id: string }>;
};

export default async function DraftPage({ params }: Params) {
  const { id } = await params;

  return (
    <main className="container" style={{ padding: "4rem 0" }}>
      <div className="card" style={{ padding: "2rem" }}>
        <h1>Draft {id}</h1>
        <p style={{ color: "var(--text-muted)" }}>Saved draft detail page with preview, revision history, and export actions.</p>
      </div>
    </main>
  );
}