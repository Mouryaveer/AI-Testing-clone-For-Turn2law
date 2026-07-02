export const serviceSlugs = [
  "partnership",
  "private-limited",
  "opc",
  "llp",
  "gst-registration",
  "gst-return-filing",
  "iec",
  "roc-filings",
  "board-documentation",
  "compliance-calendar",
  "founder-agreement",
  "legal-contracts",
  "business-structuring",
  "trademark",
  "ip-advisory",
  "ai-legal-research",
  "document-analysis",
  "on-demand-guidance",
] as const;

export type DocumentField = {
  name: string;
  label: string;
  type?: "text" | "date" | "textarea" | "number";
  placeholder?: string;
  defaultValue?: string;
};

export type DocumentTemplateMeta = {
  slug: string;
  title: string;
  shortTitle: string;
  description: string;
  tags: string[];
  accent: "gold" | "green" | "blue" | "teal" | "rose";
  fields: DocumentField[];
};

export const documentTemplates: DocumentTemplateMeta[] = [
  {
    slug: "nda",
    title: "Non-Disclosure Agreement (NDA)",
    shortTitle: "NDA Generator",
    description: "Protect sensitive confidential information and secure your business deals efficiently.",
    tags: ["Confidentiality", "Secured"],
    accent: "green",
    fields: [
      { name: "disclosing_party", label: "Disclosing Party", placeholder: "Acme Private Limited" },
      { name: "receiving_party", label: "Receiving Party", placeholder: "Beta Labs LLP" },
      { name: "effective_date", label: "Effective Date", type: "date" },
      { name: "purpose", label: "Purpose", type: "textarea", placeholder: "Evaluation of a potential business relationship" },
      { name: "confidential_information", label: "Confidential Information", type: "textarea", placeholder: "Product roadmap, pricing, source code, customer data" },
      { name: "permitted_use", label: "Permitted Use", placeholder: "Internal evaluation only" },
      { name: "term", label: "Term", placeholder: "3 years", defaultValue: "3 years" },
      { name: "termination_notice_days", label: "Termination Notice Days", type: "number", defaultValue: "15" },
      { name: "special_clauses", label: "Special Clauses", type: "textarea", placeholder: "Residual knowledge carve-out, non-solicit, injunctive relief, arbitration, etc." },
      { name: "jurisdiction", label: "Governing Law (Jurisdiction)", placeholder: "India", defaultValue: "India" },
    ],
  },
  {
    slug: "employment-agreement",
    title: "Employment Agreement",
    shortTitle: "Employment Draft",
    description: "Generate a full employment agreement with role, compensation, duties, and termination terms.",
    tags: ["Employment", "Hiring"],
    accent: "rose",
    fields: [
      { name: "employer_name", label: "Employer Name", placeholder: "Acme Private Limited" },
      { name: "employee_name", label: "Employee Name", placeholder: "Full legal name of employee" },
      { name: "designation", label: "Designation", placeholder: "Backend Engineer" },
      { name: "employment_start_date", label: "Start Date", type: "date" },
      { name: "work_location", label: "Work Location", placeholder: "Hyderabad / Remote" },
      { name: "compensation", label: "Compensation", placeholder: "INR 12 LPA plus bonus" },
      { name: "duties", label: "Key Duties", type: "textarea", placeholder: "Engineering delivery, code reviews, and production support" },
      { name: "term", label: "Employment Term", placeholder: "Ongoing until terminated in accordance with this Agreement", defaultValue: "Ongoing until terminated in accordance with this Agreement" },
      { name: "termination_notice_days", label: "Termination Notice Days", type: "number", defaultValue: "30" },
      { name: "special_clauses", label: "Special Clauses", type: "textarea", placeholder: "Confidentiality, IP ownership, garden leave, non-solicit, arbitration, etc." },
      { name: "jurisdiction", label: "Governing Law", placeholder: "India", defaultValue: "India" },
    ],
  },
  {
    slug: "service-agreement",
    title: "Service Agreement",
    shortTitle: "Service Contract",
    description: "Create a services contract with scope, deliverables, fees, and legal boilerplate.",
    tags: ["Commercial", "Deliverables"],
    accent: "blue",
    fields: [
      { name: "client_name", label: "Client Name", placeholder: "Acme Private Limited" },
      { name: "service_provider_name", label: "Service Provider", placeholder: "Beta Solutions LLP" },
      { name: "effective_date", label: "Effective Date", type: "date" },
      { name: "services_description", label: "Services Description", type: "textarea", placeholder: "Website design, development, testing, and deployment" },
      { name: "deliverables", label: "Deliverables", type: "textarea", placeholder: "Design files, codebase, launch support, maintenance window" },
      { name: "service_fees", label: "Fees", placeholder: "INR 2,50,000 in milestone payments" },
      { name: "term", label: "Term", placeholder: "6 months" },
      { name: "termination_notice_days", label: "Termination Notice Days", type: "number", defaultValue: "30" },
      { name: "special_clauses", label: "Special Clauses", type: "textarea", placeholder: "IP ownership, acceptance testing, limitation of liability, arbitration, etc." },
      { name: "jurisdiction", label: "Governing Law", placeholder: "India", defaultValue: "India" },
    ],
  },
  {
    slug: "partnership-agreement",
    title: "Partnership Agreement",
    shortTitle: "Partnership Deed",
    description: "Draft a partnership agreement with capital, profit sharing, management roles, and dissolution terms.",
    tags: ["Partnership", "Commercial"],
    accent: "green",
    fields: [
      { name: "partner_one", label: "Partner 1", placeholder: "Rahul Sharma" },
      { name: "partner_two", label: "Partner 2", placeholder: "Priya Iyer" },
      { name: "firm_name", label: "Firm Name", placeholder: "Sharma Iyer Associates" },
      { name: "business_purpose", label: "Business Purpose", type: "textarea", placeholder: "Trading and distribution of consumer electronics" },
      { name: "principal_place", label: "Principal Place", placeholder: "Hyderabad, Telangana" },
      { name: "capital_contributions", label: "Capital Contributions", type: "textarea", placeholder: "Partner 1: INR 5,00,000; Partner 2: INR 5,00,000" },
      { name: "profit_loss_share", label: "Profit / Loss Share", placeholder: "50:50" },
      { name: "management_roles", label: "Management Roles", type: "textarea", placeholder: "Partner 1: operations; Partner 2: finance and sales" },
      { name: "effective_date", label: "Effective Date", type: "date" },
      { name: "term", label: "Term", placeholder: "At will until dissolved" },
      { name: "termination_notice_days", label: "Dissolution Notice Days", type: "number", defaultValue: "14" },
      { name: "special_clauses", label: "Special Clauses", type: "textarea", placeholder: "Banking authority, new partners, non-solicit, arbitration, etc." },
      { name: "jurisdiction", label: "Governing Law", placeholder: "India", defaultValue: "India" },
    ],
  },
  {
    slug: "vendor-agreement",
    title: "Vendor Agreement",
    shortTitle: "Vendor Contract",
    description: "Generate a vendor agreement with supply scope, service levels, fees, indemnities, and termination terms.",
    tags: ["Vendor", "Procurement"],
    accent: "blue",
    fields: [
      { name: "buyer_name", label: "Buyer / Customer", placeholder: "Acme Private Limited" },
      { name: "vendor_name", label: "Vendor / Supplier", placeholder: "Beta Supplies LLP" },
      { name: "effective_date", label: "Effective Date", type: "date" },
      { name: "goods_services", label: "Goods or Services", type: "textarea", placeholder: "Cloud hosting, managed support, and implementation services" },
      { name: "service_levels", label: "Service Levels", type: "textarea", placeholder: "99.5% uptime, 4-hour response time, monthly reports" },
      { name: "fees", label: "Fees / Pricing", placeholder: "INR 1,50,000 per month plus GST" },
      { name: "payment_terms", label: "Payment Terms", placeholder: "Net 30 days from invoice date" },
      { name: "term", label: "Term", placeholder: "12 months" },
      { name: "termination_notice_days", label: "Termination Notice Days", type: "number", defaultValue: "30" },
      { name: "special_clauses", label: "Special Clauses", type: "textarea", placeholder: "Indemnity, SLA credits, audit rights, data security, arbitration, etc." },
      { name: "jurisdiction", label: "Governing Law", placeholder: "India", defaultValue: "India" },
    ],
  },
  {
    slug: "rental-agreement",
    title: "Rental Agreement",
    shortTitle: "Rental Draft",
    description: "Prepare a residential rental agreement with rent, deposit, maintenance, and termination clauses.",
    tags: ["Property", "Residential"],
    accent: "teal",
    fields: [
      { name: "landlord_name", label: "Landlord Name", placeholder: "Landlord full legal name" },
      { name: "tenant_name", label: "Tenant Name", placeholder: "Tenant full legal name" },
      { name: "property_address", label: "Property Address", type: "textarea", placeholder: "Flat number, street, city, state, PIN" },
      { name: "lease_start_date", label: "Lease Start Date", type: "date" },
      { name: "term", label: "Lease Term", placeholder: "11 months" },
      { name: "rent_amount", label: "Monthly Rent", placeholder: "INR 25,000" },
      { name: "security_deposit", label: "Security Deposit", placeholder: "INR 50,000" },
      { name: "maintenance_responsibility", label: "Maintenance Responsibility", type: "textarea", placeholder: "Landlord for structural repairs, tenant for routine upkeep" },
      { name: "termination_notice_days", label: "Termination Notice Days", type: "number", defaultValue: "30" },
      { name: "special_clauses", label: "Special Clauses", type: "textarea", placeholder: "Lock-in, painting, pets, late fee, inspection, arbitration, etc." },
      { name: "jurisdiction", label: "Governing Law", placeholder: "India", defaultValue: "India" },
    ],
  },
  {
    slug: "custom-contract",
    title: "Custom Legal Contract",
    shortTitle: "Custom Contract",
    description: "Build a contract draft when you need a tailored legal structure beyond standard templates.",
    tags: ["Flexible", "Custom Terms"],
    accent: "gold",
    fields: [
      { name: "contract_type", label: "Contract Type", placeholder: "Founder agreement, reseller agreement, agency contract" },
      { name: "party_one", label: "First Party", placeholder: "Acme Private Limited" },
      { name: "party_two", label: "Second Party", placeholder: "Beta Advisors LLP" },
      { name: "effective_date", label: "Effective Date", type: "date" },
      { name: "scope_of_work", label: "Scope or Subject Matter", type: "textarea", placeholder: "Describe the obligations, deliverables, or relationship" },
      { name: "commercial_terms", label: "Commercial Terms", type: "textarea", placeholder: "Fees, revenue share, payment milestones, or other consideration" },
      { name: "term", label: "Term", placeholder: "12 months" },
      { name: "termination_notice_days", label: "Termination Notice Days", type: "number", defaultValue: "30" },
      { name: "special_clauses", label: "Special Clauses", type: "textarea", placeholder: "Non-compete, exclusivity, indemnity, liability cap, arbitration, etc." },
      { name: "jurisdiction", label: "Governing Law", placeholder: "India", defaultValue: "India" },
    ],
  },
];

export const documentSlugs = documentTemplates.map((template) => template.slug);

export function getDocumentTemplate(slug: string) {
  return documentTemplates.find((template) => template.slug === slug);
}
