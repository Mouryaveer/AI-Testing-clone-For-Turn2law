import Link from "next/link";
import { serviceSlugs } from "../../../lib/content";
import { InfoCard, Section } from "../../../components/ui";

export default function ServicesPage() {
  return (
    <main>
      <Section title="Services catalog" eyebrow="Lead generation and service discovery" description="Grouped service pages cover company setup, compliance, contracts, IP, and AI-assisted legal guidance.">
        <div style={{ display: "grid", gap: "1rem", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))" }}>
          {serviceSlugs.map((slug) => (
            <Link key={slug} href={`/services/${slug}`}>
              <InfoCard title={slug.replaceAll("-", " ")} description="Overview, benefits, FAQ, related services, and lead capture CTA." />
            </Link>
          ))}
        </div>
      </Section>
    </main>
  );
}
