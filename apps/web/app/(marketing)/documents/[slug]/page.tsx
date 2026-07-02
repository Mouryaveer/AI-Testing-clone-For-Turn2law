import { notFound } from "next/navigation";
import { DocumentGeneratorClient } from "./DocumentGeneratorClient";
import { documentSlugs, getDocumentTemplate } from "../../../../lib/content";

type Params = {
  params: Promise<{ slug: string }>;
};

export function generateStaticParams() {
  return documentSlugs.map((slug) => ({ slug }));
}

export default async function DocumentTemplatePage({ params }: Params) {
  const { slug } = await params;
  const template = getDocumentTemplate(slug);

  if (!template) {
    notFound();
  }

  return <DocumentGeneratorClient template={template} />;
}
