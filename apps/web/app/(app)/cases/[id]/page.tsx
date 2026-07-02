type Params = {
  params: Promise<{ id: string }>;
};

export default async function CasePage({ params }: Params) {
  const { id } = await params;

  return (
    <main className="container" style={{ padding: "4rem 0" }}>
      <div className="card" style={{ padding: "2rem" }}>
        <h1>Case {id}</h1>
        <p style={{ color: "var(--text-muted)" }}>Case status, extracted entities, lawyer matches, and consultation activity will live here.</p>
      </div>
    </main>
  );
}
