type Params = {
  params: Promise<{ slug: string }>;
};

export default async function ServicePage({ params }: Params) {
  const { slug } = await params;

  return (
    <main className="container" style={{ padding: "4rem 0" }}>
      <div className="card" style={{ padding: "2rem" }}>
        <div className="pill">Service detail</div>
        <h1 style={{ textTransform: "capitalize" }}>{slug.replaceAll("-", " ")}</h1>
        <p style={{ color: "var(--text-muted)", lineHeight: 1.8 }}>
          This page is structured for overview content, benefits, FAQs, related services, and a lead form connected to the public contact API.
        </p>
      </div>
    </main>
  );
}
