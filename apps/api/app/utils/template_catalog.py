from __future__ import annotations

from functools import lru_cache
from typing import Any


COMMON_TEMPLATE_BODY = """
<h1>{{ document_title }}</h1>
<p><strong>Jurisdiction:</strong> {{ jurisdiction }}</p>
<p><strong>Important:</strong> {{ disclaimer }}</p>
{% for section in sections %}
<h2>{{ loop.index }}. {{ section.heading }}</h2>
{% for paragraph in section.paragraphs %}
<p>{{ paragraph }}</p>
{% endfor %}
{% endfor %}
""".strip()


def _field(
    name: str,
    label: str,
    *,
    placeholder: str | None = None,
    field_type: str = "text",
    default_value: str | None = None,
    aliases: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "name": name,
        "label": label,
        "placeholder": placeholder,
        "type": field_type,
        "default_value": default_value,
        "aliases": aliases or [],
    }


DEFAULT_TEMPLATE_DEFINITIONS: tuple[dict[str, Any], ...] = (
    # ──────────────────────────────────────────────
    # 1. Non-Disclosure Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "nda",
        "name": "Non-Disclosure Agreement",
        "category": "contracts",
        "aliases": [
            "nda",
            "non disclosure agreement",
            "confidentiality agreement",
        ],
        "schema": {
            "effective_date": "Effective date of the agreement",
            "disclosing_party": "Full legal name of the disclosing party",
            "receiving_party": "Full legal name of the receiving party",
            "purpose": "Why the confidential information is being shared",
            "confidential_information": "What information will be treated as confidential",
            "permitted_use": "How the receiving party may use the confidential information",
            "term": "Confidentiality term",
            "termination_notice_days": "Written notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("effective_date", "Effective Date", placeholder="24-04-2026", field_type="date"),
            _field("disclosing_party", "Disclosing Party", placeholder="Acme Private Limited"),
            _field("receiving_party", "Receiving Party", placeholder="Beta Labs LLP"),
            _field(
                "purpose",
                "Purpose",
                placeholder="Evaluation of a potential investment, partnership, or business relationship",
                field_type="textarea",
            ),
            _field(
                "confidential_information",
                "Confidential Information",
                placeholder="Product roadmap, customer data, pricing, source code, financial information",
                field_type="textarea",
            ),
            _field("permitted_use", "Permitted Use", placeholder="Internal evaluation only"),
            _field("term", "Confidentiality Term", placeholder="3 years", default_value="3 years"),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="15",
                field_type="number",
                default_value="15",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Residual knowledge carve-out, non-solicit, injunctive relief, arbitration, etc.",
                field_type="textarea",
            ),
            _field(
                "jurisdiction",
                "Governing Law (Jurisdiction)",
                placeholder="India",
                default_value="India",
                aliases=["governing law", "governing law jurisdiction"],
            ),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 2. Employment Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "employment-agreement",
        "name": "Employment Agreement",
        "category": "employment",
        "aliases": [
            "employment agreement",
            "employment contract",
            "appointment agreement",
            "employee contract",
            "offer letter",
        ],
        "schema": {
            "employer_name": "Employer legal name",
            "employee_name": "Employee full legal name",
            "designation": "Designation or role title",
            "employment_start_date": "Employment commencement date",
            "work_location": "Primary work location",
            "compensation": "Salary and compensation details",
            "duties": "Key duties and responsibilities",
            "term": "Nature or duration of employment",
            "termination_notice_days": "Notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("employer_name", "Employer Name", placeholder="Acme Private Limited"),
            _field("employee_name", "Employee Name", placeholder="Full legal name of employee"),
            _field("designation", "Designation", placeholder="Backend Engineer"),
            _field("employment_start_date", "Start Date", placeholder="24-04-2026", field_type="date"),
            _field("work_location", "Work Location", placeholder="Hyderabad / Remote"),
            _field("compensation", "Compensation", placeholder="INR 12 LPA plus bonus"),
            _field(
                "duties",
                "Key Duties",
                placeholder="Engineering delivery, code reviews, and production support",
                field_type="textarea",
            ),
            _field(
                "term",
                "Employment Term",
                placeholder="Ongoing until terminated in accordance with this Agreement",
                default_value="Ongoing until terminated in accordance with this Agreement",
            ),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="30",
                field_type="number",
                default_value="30",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Confidentiality, IP ownership, garden leave, non-solicit, arbitration, etc.",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 3. Service Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "service-agreement",
        "name": "Service Agreement",
        "category": "commercial",
        "aliases": [
            "service agreement",
            "services agreement",
            "consulting agreement",
        ],
        "schema": {
            "client_name": "Client legal name",
            "service_provider_name": "Service provider legal name",
            "effective_date": "Effective date of the agreement",
            "services_description": "Description of services",
            "service_fees": "Fees or payment structure",
            "deliverables": "Deliverables and milestones",
            "term": "Term of the agreement",
            "termination_notice_days": "Notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("client_name", "Client Name", placeholder="Acme Private Limited"),
            _field("service_provider_name", "Service Provider", placeholder="Beta Solutions LLP"),
            _field("effective_date", "Effective Date", placeholder="24-04-2026", field_type="date"),
            _field(
                "services_description",
                "Services Description",
                placeholder="Website design, development, testing, and deployment",
                field_type="textarea",
            ),
            _field(
                "deliverables",
                "Deliverables",
                placeholder="Design files, codebase, launch support, maintenance window",
                field_type="textarea",
            ),
            _field("service_fees", "Fees", placeholder="INR 2,50,000 in milestone payments"),
            _field("term", "Term", placeholder="6 months"),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="30",
                field_type="number",
                default_value="30",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="IP ownership, acceptance testing, limitation of liability, arbitration, etc.",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    {
        "slug": "partnership-agreement",
        "name": "Partnership Agreement",
        "category": "commercial",
        "aliases": [
            "partnership agreement",
            "partnership deed",
            "firm partnership agreement",
            "business partnership agreement",
        ],
        "schema": {
            "partner_one": "Full legal name of the first partner",
            "partner_two": "Full legal name of the second partner",
            "firm_name": "Name of the partnership firm",
            "business_purpose": "Business activity of the partnership",
            "principal_place": "Principal place of business",
            "capital_contributions": "Capital contributions by partners",
            "profit_loss_share": "Profit and loss sharing ratio",
            "management_roles": "Management duties and authority of each partner",
            "effective_date": "Effective date of the partnership",
            "term": "Duration of the partnership",
            "termination_notice_days": "Written notice period for dissolution or retirement, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("partner_one", "Partner 1", placeholder="Rahul Sharma"),
            _field("partner_two", "Partner 2", placeholder="Priya Iyer"),
            _field("firm_name", "Firm Name", placeholder="Sharma Iyer Associates"),
            _field("business_purpose", "Business Purpose", placeholder="Trading and distribution of consumer electronics", field_type="textarea"),
            _field("principal_place", "Principal Place of Business", placeholder="Hyderabad, Telangana"),
            _field("capital_contributions", "Capital Contributions", placeholder="Partner 1: INR 5,00,000; Partner 2: INR 5,00,000", field_type="textarea"),
            _field("profit_loss_share", "Profit / Loss Share", placeholder="50:50"),
            _field("management_roles", "Management Roles", placeholder="Partner 1: operations; Partner 2: finance and sales", field_type="textarea"),
            _field("effective_date", "Effective Date", placeholder="05-06-2026", field_type="date"),
            _field("term", "Term", placeholder="At will until dissolved"),
            _field("termination_notice_days", "Dissolution Notice Days", placeholder="14", field_type="number", default_value="14"),
            _field("special_clauses", "Special Clauses", placeholder="Banking authority, admission of new partners, non-solicit, arbitration, etc.", field_type="textarea"),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    {
        "slug": "vendor-agreement",
        "name": "Vendor Agreement",
        "category": "commercial",
        "aliases": [
            "vendor agreement",
            "supplier agreement",
            "procurement agreement",
            "vendor contract",
        ],
        "schema": {
            "buyer_name": "Buyer or customer legal name",
            "vendor_name": "Vendor or supplier legal name",
            "effective_date": "Effective date of the agreement",
            "goods_services": "Goods or services supplied by the vendor",
            "service_levels": "Service levels, quality standards, or acceptance criteria",
            "fees": "Fees, pricing, or purchase consideration",
            "payment_terms": "Payment schedule and invoicing terms",
            "term": "Term of the agreement",
            "termination_notice_days": "Notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("buyer_name", "Buyer / Customer", placeholder="Acme Private Limited"),
            _field("vendor_name", "Vendor / Supplier", placeholder="Beta Supplies LLP"),
            _field("effective_date", "Effective Date", placeholder="05-06-2026", field_type="date"),
            _field("goods_services", "Goods or Services", placeholder="Cloud hosting, managed support, and implementation services", field_type="textarea"),
            _field("service_levels", "Service Levels", placeholder="99.5% uptime, 4-hour response time, monthly service reports", field_type="textarea"),
            _field("fees", "Fees / Pricing", placeholder="INR 1,50,000 per month plus GST"),
            _field("payment_terms", "Payment Terms", placeholder="Net 30 days from invoice date"),
            _field("term", "Term", placeholder="12 months"),
            _field("termination_notice_days", "Termination Notice Days", placeholder="30", field_type="number", default_value="30"),
            _field("special_clauses", "Special Clauses", placeholder="Indemnity, SLA credits, audit rights, data security, arbitration, etc.", field_type="textarea"),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 4. Rental Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "rental-agreement",
        "name": "Rental Agreement",
        "category": "property",
        "aliases": [
            "rental agreement",
            "rent agreement",
            "lease agreement",
            "residential rental agreement",
        ],
        "schema": {
            "landlord_name": "Landlord legal name",
            "tenant_name": "Tenant legal name",
            "property_address": "Full property address",
            "lease_start_date": "Lease commencement date",
            "term": "Duration of tenancy",
            "rent_amount": "Monthly rent amount",
            "security_deposit": "Security deposit amount",
            "maintenance_responsibility": "Maintenance and utility responsibility",
            "termination_notice_days": "Notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("landlord_name", "Landlord Name", placeholder="Landlord full legal name"),
            _field("tenant_name", "Tenant Name", placeholder="Tenant full legal name"),
            _field(
                "property_address",
                "Property Address",
                placeholder="Flat number, street, city, state, PIN",
                field_type="textarea",
            ),
            _field("lease_start_date", "Lease Start Date", placeholder="24-04-2026", field_type="date"),
            _field("term", "Lease Term", placeholder="11 months"),
            _field("rent_amount", "Monthly Rent", placeholder="INR 25,000"),
            _field("security_deposit", "Security Deposit", placeholder="INR 50,000"),
            _field(
                "maintenance_responsibility",
                "Maintenance Responsibility",
                placeholder="Landlord for structural repairs, tenant for routine upkeep",
                field_type="textarea",
            ),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="30",
                field_type="number",
                default_value="30",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Lock-in, painting, pets, late fee, inspection, arbitration, etc.",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 5. Custom Legal Contract
    # ──────────────────────────────────────────────
    {
        "slug": "custom-contract",
        "name": "Custom Legal Contract",
        "category": "custom",
        "aliases": [
            "custom contract",
            "custom agreement",
            "legal contract",
            "contract draft",
        ],
        "schema": {
            "contract_type": "What kind of contract is required",
            "party_one": "First party legal name",
            "party_two": "Second party legal name",
            "effective_date": "Effective date of the agreement",
            "scope_of_work": "Subject matter or scope of obligations",
            "commercial_terms": "Commercial terms, fees, or consideration",
            "term": "Contract term",
            "termination_notice_days": "Notice period for termination, in days",
            "special_clauses": "Any special clauses or negotiated terms",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field(
                "contract_type",
                "Contract Type",
                placeholder="Founder agreement, reseller agreement, agency contract",
            ),
            _field("party_one", "First Party", placeholder="Acme Private Limited"),
            _field("party_two", "Second Party", placeholder="Beta Advisors LLP"),
            _field("effective_date", "Effective Date", placeholder="24-04-2026", field_type="date"),
            _field(
                "scope_of_work",
                "Scope or Subject Matter",
                placeholder="Describe the obligations, deliverables, or relationship",
                field_type="textarea",
            ),
            _field(
                "commercial_terms",
                "Commercial Terms",
                placeholder="Fees, revenue share, payment milestones, or other consideration",
                field_type="textarea",
            ),
            _field("term", "Term", placeholder="12 months"),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="30",
                field_type="number",
                default_value="30",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Non-compete, exclusivity, indemnity, liability cap, arbitration, etc.",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 6. Founders Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "founders-agreement",
        "name": "Founders Agreement",
        "category": "startup",
        "aliases": [
            "founders agreement",
            "co-founders agreement",
            "co-founder agreement",
            "founder pact",
        ],
        "schema": {
            "founder_1_name": "Full legal name of the first founder",
            "founder_2_name": "Full legal name of the second founder",
            "company_name": "Name of the company being incorporated or operated",
            "business_purpose": "Principal business activity and objects of the company",
            "equity_split": "Percentage equity allocation among founders",
            "vesting_schedule": "Vesting schedule and milestones for founder equity",
            "effective_date": "Effective date of the agreement",
            "roles_responsibilities": "Designation, duties, and decision-making authority of each founder",
            "ip_assignment_scope": "Scope of intellectual property assigned to the company",
            "non_compete_period": "Duration and scope of non-compete and non-solicit obligations",
            "decision_making": "Mechanism for board or founder-level decision-making and deadlock resolution",
            "founder_exit_terms": "Terms governing voluntary or involuntary exit of a founder",
            "termination_notice_days": "Written notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("founder_1_name", "Founder 1 Name", placeholder="Rahul Sharma"),
            _field("founder_2_name", "Founder 2 Name", placeholder="Priya Iyer"),
            _field("company_name", "Company Name", placeholder="InnoTech Solutions Private Limited"),
            _field(
                "business_purpose",
                "Business Purpose",
                placeholder="Development and commercialisation of SaaS products for the Indian MSME segment",
                field_type="textarea",
            ),
            _field(
                "equity_split",
                "Equity Split",
                placeholder="Founder 1: 60%, Founder 2: 40%",
            ),
            _field(
                "vesting_schedule",
                "Vesting Schedule",
                placeholder="4-year vesting with a 1-year cliff, monthly vesting thereafter",
            ),
            _field("effective_date", "Effective Date", placeholder="05-06-2026", field_type="date"),
            _field(
                "roles_responsibilities",
                "Roles & Responsibilities",
                placeholder="Founder 1: CEO – strategy, fundraising, business development; Founder 2: CTO – product, engineering, technology",
                field_type="textarea",
            ),
            _field(
                "ip_assignment_scope",
                "IP Assignment Scope",
                placeholder="All prior and future IP relating to the business shall vest exclusively in the Company",
                field_type="textarea",
            ),
            _field(
                "non_compete_period",
                "Non-Compete Period",
                placeholder="2 years from the date of cessation",
            ),
            _field(
                "decision_making",
                "Decision-Making",
                placeholder="Unanimous consent for Reserved Matters; majority for ordinary business decisions",
                field_type="textarea",
            ),
            _field(
                "founder_exit_terms",
                "Founder Exit Terms",
                placeholder="Reverse vesting, right of first refusal, good-leaver / bad-leaver provisions",
                field_type="textarea",
            ),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="30",
                field_type="number",
                default_value="30",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Anti-dilution, sweat equity, IP indemnity, arbitration under Arbitration and Conciliation Act, 1996",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 7. Shareholders Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "shareholders-agreement",
        "name": "Shareholders Agreement",
        "category": "startup",
        "aliases": [
            "shareholders agreement",
            "sha",
            "shareholder agreement",
            "investor agreement",
        ],
        "schema": {
            "company_name": "Company legal name",
            "shareholder_1_name": "Full legal name of the first shareholder",
            "shareholder_1_shareholding": "Percentage shareholding of the first shareholder",
            "shareholder_2_name": "Full legal name of the second shareholder",
            "shareholder_2_shareholding": "Percentage shareholding of the second shareholder",
            "board_composition": "Composition and nomination rights for the Board of Directors",
            "reserved_matters": "Matters requiring special or supermajority consent",
            "transfer_restrictions": "Restrictions on transfer of shares including ROFR and lock-in",
            "drag_tag_rights": "Drag-along and tag-along rights and thresholds",
            "dividend_policy": "Dividend declaration and distribution policy",
            "information_rights": "Shareholder information and inspection rights",
            "effective_date": "Effective date of the agreement",
            "termination_notice_days": "Written notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("company_name", "Company Name", placeholder="InnoTech Solutions Private Limited"),
            _field("shareholder_1_name", "Shareholder 1 Name", placeholder="Rahul Sharma"),
            _field("shareholder_1_shareholding", "Shareholder 1 Holding (%)", placeholder="55%"),
            _field("shareholder_2_name", "Shareholder 2 Name", placeholder="Alpha Ventures Fund I"),
            _field("shareholder_2_shareholding", "Shareholder 2 Holding (%)", placeholder="25%"),
            _field(
                "board_composition",
                "Board Composition",
                placeholder="3 Directors: 2 nominated by Promoters, 1 nominated by Investor",
                field_type="textarea",
            ),
            _field(
                "reserved_matters",
                "Reserved Matters",
                placeholder="Issuance of new shares, related-party transactions, change of control, amendment to AoA",
                field_type="textarea",
            ),
            _field(
                "transfer_restrictions",
                "Transfer Restrictions",
                placeholder="Lock-in of 3 years for Promoters; ROFR in favour of existing shareholders",
                field_type="textarea",
            ),
            _field(
                "drag_tag_rights",
                "Drag-Along & Tag-Along Rights",
                placeholder="Drag-along triggered at 75% consent; tag-along on any secondary sale",
                field_type="textarea",
            ),
            _field(
                "dividend_policy",
                "Dividend Policy",
                placeholder="At discretion of the Board subject to statutory requirements under the Companies Act, 2013",
                field_type="textarea",
            ),
            _field(
                "information_rights",
                "Information Rights",
                placeholder="Quarterly financials, annual audited statements, board meeting minutes",
                field_type="textarea",
            ),
            _field("effective_date", "Effective Date", placeholder="05-06-2026", field_type="date"),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="30",
                field_type="number",
                default_value="30",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Anti-dilution, liquidation preference, pre-emptive rights, arbitration under Arbitration and Conciliation Act, 1996",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 8. Term Sheet
    # ──────────────────────────────────────────────
    {
        "slug": "term-sheet",
        "name": "Term Sheet",
        "category": "startup",
        "aliases": [
            "term sheet",
            "investment term sheet",
            "funding term sheet",
        ],
        "schema": {
            "company_name": "Company legal name",
            "investor_name": "Full legal name of the investor or lead investor",
            "investment_amount": "Total investment amount proposed",
            "pre_money_valuation": "Pre-money valuation of the company",
            "security_type": "Type of security to be issued (e.g. CCPS, CCD, equity)",
            "liquidation_preference": "Liquidation preference multiple and participation rights",
            "anti_dilution": "Anti-dilution protection mechanism",
            "board_seats": "Board seat allocation for the investor",
            "esop_pool_size": "ESOP pool size as a percentage of fully-diluted capital",
            "conditions_precedent": "Conditions precedent to closing",
            "exclusivity_period": "Exclusivity or no-shop period in days",
            "effective_date": "Date of issuance of the term sheet",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("company_name", "Company Name", placeholder="InnoTech Solutions Private Limited"),
            _field("investor_name", "Investor Name", placeholder="Alpha Ventures Fund I"),
            _field("investment_amount", "Investment Amount", placeholder="INR 5,00,00,000 (INR Five Crore)"),
            _field("pre_money_valuation", "Pre-Money Valuation", placeholder="INR 20,00,00,000 (INR Twenty Crore)"),
            _field(
                "security_type",
                "Security Type",
                placeholder="Compulsorily Convertible Preference Shares (CCPS)",
            ),
            _field(
                "liquidation_preference",
                "Liquidation Preference",
                placeholder="1x non-participating liquidation preference",
            ),
            _field(
                "anti_dilution",
                "Anti-Dilution",
                placeholder="Broad-based weighted average anti-dilution",
            ),
            _field(
                "board_seats",
                "Board Seats",
                placeholder="1 Board seat for the Investor; 1 Board observer right",
            ),
            _field(
                "esop_pool_size",
                "ESOP Pool Size",
                placeholder="10% of fully-diluted share capital",
            ),
            _field(
                "conditions_precedent",
                "Conditions Precedent",
                placeholder="Satisfactory due diligence, legal documentation, RBI/FEMA compliance (if applicable)",
                field_type="textarea",
            ),
            _field(
                "exclusivity_period",
                "Exclusivity Period",
                placeholder="60 days",
            ),
            _field("effective_date", "Effective Date", placeholder="05-06-2026", field_type="date"),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Founder lock-in, information rights, key-man insurance, arbitration",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 9. Advisory Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "advisory-agreement",
        "name": "Advisory Agreement",
        "category": "startup",
        "aliases": [
            "advisory agreement",
            "advisor agreement",
            "startup advisor agreement",
            "mentor agreement",
        ],
        "schema": {
            "company_name": "Company legal name",
            "advisor_name": "Full legal name of the advisor",
            "advisory_scope": "Scope of advisory services to be rendered",
            "compensation_type": "Type of compensation (equity, cash, or hybrid)",
            "equity_percentage": "Equity or ESOP percentage offered to the advisor",
            "vesting_schedule": "Vesting schedule for advisor equity",
            "effective_date": "Effective date of the agreement",
            "term": "Duration of the advisory engagement",
            "confidentiality_scope": "Scope of confidentiality obligations",
            "non_compete_period": "Duration and scope of non-compete obligations",
            "termination_notice_days": "Written notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("company_name", "Company Name", placeholder="InnoTech Solutions Private Limited"),
            _field("advisor_name", "Advisor Name", placeholder="Dr. Anil Mehta"),
            _field(
                "advisory_scope",
                "Advisory Scope",
                placeholder="Go-to-market strategy, investor introductions, and product-market fit guidance",
                field_type="textarea",
            ),
            _field(
                "compensation_type",
                "Compensation Type",
                placeholder="Equity only",
            ),
            _field(
                "equity_percentage",
                "Equity Percentage",
                placeholder="0.5% of fully-diluted share capital",
            ),
            _field(
                "vesting_schedule",
                "Vesting Schedule",
                placeholder="2-year vesting with a 6-month cliff, quarterly vesting thereafter",
            ),
            _field("effective_date", "Effective Date", placeholder="05-06-2026", field_type="date"),
            _field("term", "Term", placeholder="24 months"),
            _field(
                "confidentiality_scope",
                "Confidentiality Scope",
                placeholder="All business plans, financials, product roadmap, customer data, and proprietary technology",
                field_type="textarea",
            ),
            _field(
                "non_compete_period",
                "Non-Compete Period",
                placeholder="1 year from termination of this Agreement",
            ),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="15",
                field_type="number",
                default_value="15",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Conflict of interest disclosure, IP assignment, arbitration under Arbitration and Conciliation Act, 1996",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 10. ESOP Grant Letter
    # ──────────────────────────────────────────────
    {
        "slug": "esop-grant-letter",
        "name": "ESOP Grant Letter",
        "category": "startup",
        "aliases": [
            "esop grant letter",
            "esop",
            "stock option grant",
            "employee stock option",
            "esop agreement",
        ],
        "schema": {
            "company_name": "Company legal name",
            "employee_name": "Full legal name of the employee / grantee",
            "designation": "Designation or role title of the grantee",
            "grant_date": "Date of grant of the stock options",
            "number_of_options": "Number of stock options granted",
            "exercise_price": "Exercise price per option",
            "vesting_schedule": "Vesting schedule and milestones for the options",
            "cliff_period": "Initial cliff period before any options vest",
            "exercise_period": "Period within which vested options must be exercised",
            "termination_provisions": "Treatment of options upon termination of employment",
            "lock_in_period": "Lock-in or holding period post-exercise",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("company_name", "Company Name", placeholder="InnoTech Solutions Private Limited"),
            _field("employee_name", "Employee Name", placeholder="Suresh Kumar"),
            _field("designation", "Designation", placeholder="Senior Software Engineer"),
            _field("grant_date", "Grant Date", placeholder="05-06-2026", field_type="date"),
            _field("number_of_options", "Number of Options", placeholder="10,000", field_type="number"),
            _field("exercise_price", "Exercise Price", placeholder="INR 10 per option"),
            _field(
                "vesting_schedule",
                "Vesting Schedule",
                placeholder="4-year vesting with a 1-year cliff; monthly vesting thereafter",
            ),
            _field("cliff_period", "Cliff Period", placeholder="1 year from the Grant Date"),
            _field("exercise_period", "Exercise Period", placeholder="5 years from the date of vesting"),
            _field(
                "termination_provisions",
                "Termination Provisions",
                placeholder="Unvested options lapse on termination; vested options exercisable within 90 days of last working day",
                field_type="textarea",
            ),
            _field(
                "lock_in_period",
                "Lock-In Period",
                placeholder="1 year from the date of exercise, as per SEBI (SBEB & SE) Regulations, 2021, if applicable",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Accelerated vesting on change of control, tax gross-up, cashless exercise, Companies Act 2013 compliance",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 11. IP Assignment Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "ip-assignment",
        "name": "IP Assignment Agreement",
        "category": "startup",
        "aliases": [
            "ip assignment",
            "intellectual property assignment",
            "ip transfer",
            "ip deed of assignment",
        ],
        "schema": {
            "assignor_name": "Full legal name of the assignor (transferring party)",
            "assignee_name": "Full legal name of the assignee (receiving party)",
            "ip_description": "Detailed description of the intellectual property being assigned",
            "consideration": "Consideration or compensation for the assignment",
            "effective_date": "Effective date of the assignment",
            "further_assurances": "Obligations to execute further documents to perfect the assignment",
            "representations": "Representations and warranties of the assignor regarding ownership and non-encumbrance",
            "termination_notice_days": "Written notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("assignor_name", "Assignor Name", placeholder="Rahul Sharma"),
            _field("assignee_name", "Assignee Name", placeholder="InnoTech Solutions Private Limited"),
            _field(
                "ip_description",
                "IP Description",
                placeholder="Source code, algorithms, databases, trade secrets, trademarks, and all related documentation for the 'FinClaw' platform",
                field_type="textarea",
            ),
            _field(
                "consideration",
                "Consideration",
                placeholder="INR 1,00,000 (Rupees One Lakh only) and allotment of equity shares",
            ),
            _field("effective_date", "Effective Date", placeholder="05-06-2026", field_type="date"),
            _field(
                "further_assurances",
                "Further Assurances",
                placeholder="The Assignor shall execute all further deeds, documents, and filings necessary to perfect and register the assignment",
                field_type="textarea",
            ),
            _field(
                "representations",
                "Representations & Warranties",
                placeholder="Sole and absolute owner; no encumbrances, liens, or third-party claims; no infringement of any third-party IP rights",
                field_type="textarea",
            ),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="30",
                field_type="number",
                default_value="30",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Moral rights waiver, worldwide assignment, stamp duty advisory, arbitration under Arbitration and Conciliation Act, 1996",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 12. Board Resolution
    # ──────────────────────────────────────────────
    {
        "slug": "board-resolution",
        "name": "Board Resolution",
        "category": "corporate",
        "aliases": [
            "board resolution",
            "corporate resolution",
            "board meeting resolution",
            "directors resolution",
        ],
        "schema": {
            "company_name": "Company legal name",
            "cin_number": "Corporate Identity Number (CIN) of the company",
            "registered_office": "Registered office address of the company",
            "meeting_date": "Date of the Board meeting",
            "meeting_time": "Time of commencement of the Board meeting",
            "meeting_venue": "Venue or mode (physical / video conferencing) of the Board meeting",
            "quorum_present": "Confirmation that the quorum was present as per Section 174 of the Companies Act, 2013",
            "chairperson_name": "Name of the Chairperson presiding over the meeting",
            "resolution_subject": "Subject matter of the resolution",
            "resolution_text": "Full text of the resolution as passed",
            "directors_present": "Names and DIN of Directors present at the meeting",
            "special_clauses": "Any additional authorisations or noting",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("company_name", "Company Name", placeholder="InnoTech Solutions Private Limited"),
            _field("cin_number", "CIN Number", placeholder="U72200TG2026PTC123456"),
            _field(
                "registered_office",
                "Registered Office",
                placeholder="Plot 42, HITEC City, Madhapur, Hyderabad, Telangana – 500081",
                field_type="textarea",
            ),
            _field("meeting_date", "Meeting Date", placeholder="05-06-2026", field_type="date"),
            _field("meeting_time", "Meeting Time", placeholder="11:00 AM IST"),
            _field(
                "meeting_venue",
                "Meeting Venue",
                placeholder="Registered office of the Company / via video conferencing",
            ),
            _field(
                "quorum_present",
                "Quorum Present",
                placeholder="Yes – quorum present as per Section 174 of the Companies Act, 2013",
            ),
            _field("chairperson_name", "Chairperson Name", placeholder="Rahul Sharma"),
            _field(
                "resolution_subject",
                "Resolution Subject",
                placeholder="Approval of allotment of equity shares on a preferential basis",
            ),
            _field(
                "resolution_text",
                "Resolution Text",
                placeholder="RESOLVED THAT pursuant to Section 62(1)(c) of the Companies Act, 2013 and the rules made thereunder ...",
                field_type="textarea",
            ),
            _field(
                "directors_present",
                "Directors Present",
                placeholder="1. Rahul Sharma (DIN: 00000001); 2. Priya Iyer (DIN: 00000002)",
                field_type="textarea",
            ),
            _field(
                "special_clauses",
                "Special Clauses / Additional Authorisations",
                placeholder="Authorise Company Secretary to file Form PAS-3 with the Registrar of Companies",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
    # ──────────────────────────────────────────────
    # 13. Consultancy Agreement
    # ──────────────────────────────────────────────
    {
        "slug": "consultancy-agreement",
        "name": "Consultancy Agreement",
        "category": "startup",
        "aliases": [
            "consultancy agreement",
            "consultant agreement",
            "startup consultancy",
            "freelance consultancy",
        ],
        "schema": {
            "company_name": "Company legal name",
            "consultant_name": "Full legal name of the consultant",
            "scope_of_work": "Detailed scope of consultancy services",
            "deliverables": "Deliverables and milestones",
            "consideration": "Fees or consideration for the consultancy",
            "payment_terms": "Payment schedule and invoicing terms",
            "effective_date": "Effective date of the agreement",
            "term": "Duration of the consultancy engagement",
            "ip_ownership": "Ownership of intellectual property created during the engagement",
            "confidentiality_scope": "Scope of confidentiality obligations",
            "termination_notice_days": "Written notice period for termination, in days",
            "special_clauses": "Any negotiated or special clauses",
            "jurisdiction": "Governing law and venue",
        },
        "fields": [
            _field("company_name", "Company Name", placeholder="InnoTech Solutions Private Limited"),
            _field("consultant_name", "Consultant Name", placeholder="Vikram Rao"),
            _field(
                "scope_of_work",
                "Scope of Work",
                placeholder="Market research, competitive analysis, and GTM strategy for the North India market",
                field_type="textarea",
            ),
            _field(
                "deliverables",
                "Deliverables",
                placeholder="Market analysis report, channel partner shortlist, and quarterly review presentations",
                field_type="textarea",
            ),
            _field(
                "consideration",
                "Consideration",
                placeholder="INR 3,00,000 (Rupees Three Lakh only) payable in monthly instalments",
            ),
            _field(
                "payment_terms",
                "Payment Terms",
                placeholder="Monthly invoicing; payment within 15 days of receipt of invoice",
            ),
            _field("effective_date", "Effective Date", placeholder="05-06-2026", field_type="date"),
            _field("term", "Term", placeholder="6 months"),
            _field(
                "ip_ownership",
                "IP Ownership",
                placeholder="All work product and deliverables shall be the exclusive property of the Company",
                field_type="textarea",
            ),
            _field(
                "confidentiality_scope",
                "Confidentiality Scope",
                placeholder="All business plans, financials, customer data, product roadmap, and proprietary information",
                field_type="textarea",
            ),
            _field(
                "termination_notice_days",
                "Termination Notice Days",
                placeholder="15",
                field_type="number",
                default_value="15",
            ),
            _field(
                "special_clauses",
                "Special Clauses",
                placeholder="Non-solicit, conflict of interest, independent contractor status, TDS under Section 194J, arbitration",
                field_type="textarea",
            ),
            _field("jurisdiction", "Governing Law", placeholder="India", default_value="India"),
        ],
        "body": COMMON_TEMPLATE_BODY,
    },
)


def _normalize(value: str) -> str:
    return " ".join(value.lower().replace("-", " ").replace("_", " ").split())


@lru_cache
def get_template_definitions() -> dict[str, dict[str, Any]]:
    return {item["slug"]: item for item in DEFAULT_TEMPLATE_DEFINITIONS}


def resolve_template_definition(document_type: str | None) -> dict[str, Any] | None:
    """Resolve a user-supplied document type string to a template definition.

    Matching strategy (evaluated in order):
    1. **Exact match** – normalised query equals a slug, name, or alias.
    2. **Fuzzy / substring match** – normalised query is *contained in*
       (or *contains*) any slug, name, or alias.  The shortest matching
       candidate wins so that more-specific templates are preferred.
    """
    if not document_type:
        return None

    normalized = _normalize(document_type)

    # ── Pass 1: exact match on slug / name / alias ──────────────
    for item in get_template_definitions().values():
        candidates = [item["slug"], item["name"], *item.get("aliases", [])]
        if normalized in {_normalize(c) for c in candidates}:
            return item

    # ── Pass 2: substring / fuzzy fallback ──────────────────────
    best_match: dict[str, Any] | None = None
    best_score: int = 0  # higher is better

    for item in get_template_definitions().values():
        candidates = [item["slug"], item["name"], *item.get("aliases", [])]
        for candidate in candidates:
            norm_candidate = _normalize(candidate)
            if normalized in norm_candidate or norm_candidate in normalized:
                # Prefer longer overlap → use length of the shorter string
                score = min(len(normalized), len(norm_candidate))
                if score > best_score:
                    best_score = score
                    best_match = item

    return best_match
