from __future__ import annotations

import re
from typing import Any, Sequence

from langchain_core.messages import BaseMessage


DOCUMENT_KEYWORDS = ("create", "generate", "draft", "agreement", "nda")
GREETING_TEXTS = {"hi", "hello", "hey", "hi.", "hello.", "hey."}


def latest_human_text(messages: Sequence[BaseMessage]) -> str:
    for message in reversed(messages):
        if getattr(message, "type", None) == "human":
            return str(message.content or "")
    return str(messages[-1].content or "") if messages else ""


def should_force_agent(text: str) -> bool:
    value = text.lower()
    return any(keyword in value for keyword in DOCUMENT_KEYWORDS)


def is_simple_greeting(text: str) -> bool:
    value = " ".join(text.lower().split()).strip()
    return value in GREETING_TEXTS


def detect_document_type(text: str) -> str | None:
    value = " ".join(text.lower().replace("-", " ").replace("_", " ").split())
    if re.search(r"\bnda\b", value) or "non disclosure" in value or "confidentiality" in value:
        return "Non-Disclosure Agreement"
    if "minutes" in value or re.search(r"\bmom\b", value):
        return "Minutes of Meeting"
    if "memorandum of understanding" in value or re.search(r"\bmou\b", value):
        return "Memorandum of Understanding"
    if "ip assignment" in value or "intellectual property assignment" in value or "ip transfer" in value:
        return "IP Assignment Agreement"
    if "employment" in value or "offer letter" in value or "employment offer" in value or "appointment letter" in value:
        return "Employment Agreement"
    if "partnership agreement" in value or "partnership deed" in value or "business partnership" in value:
        return "Partnership Agreement"
    if "vendor agreement" in value or "supplier agreement" in value or "procurement agreement" in value or "vendor contract" in value:
        return "Vendor Agreement"
    if "service agreement" in value or "services agreement" in value or "consulting agreement" in value:
        return "Service Agreement"
    if "rent" in value or "rental" in value or "lease" in value:
        return "Rental Agreement"
    # --- Startup-focused document types ---
    if "founders" in value or "co-founder" in value or "founder agreement" in value:
        return "Co-Founders Agreement"
    if "shareholders" in value or re.search(r"\bsha\b", value) or "shareholder agreement" in value:
        return "Shareholders Agreement"
    if "term sheet" in value or "investment term" in value:
        return "Term Sheet"
    if "advisory" in value or "advisor agreement" in value or "mentor agreement" in value:
        return "Advisory Agreement"
    if re.search(r"\besop\b", value) or "stock option" in value or "employee stock" in value:
        return "ESOP Grant Letter"
    if "board resolution" in value or "corporate resolution" in value or "directors resolution" in value:
        return "Board Resolution"
    if "consultancy" in value or "consultant agreement" in value or "startup consult" in value:
        return "Consultancy Agreement"
    # --- End startup-focused document types ---
    if "contract" in value or "agreement" in value:
        return "Custom Legal Contract"
    return None


def detect_intent_from_text(text: str) -> dict[str, str | None]:
    if is_simple_greeting(text):
        return {
            "intent": "legal_question",
            "action": "greeting",
            "document_type": None,
        }
    if should_force_agent(text):
        return {
            "intent": "document_generation",
            "action": "document_generation",
            "document_type": detect_document_type(text) or "Custom Legal Contract",
        }
    return {"intent": "legal_guidance", "action": "legal_guidance", "document_type": None}


def _match(pattern: str, text: str) -> str | None:
    found = re.search(pattern, text, flags=re.IGNORECASE)
    if not found:
        return None
    return " ".join(found.group(1).strip(" .,\n\t").split())


def _extract_party_pair(text: str) -> tuple[str | None, str | None]:
    found = re.search(
        r"(?:between|by and between)\s+(.+?)\s+(?:and|with)\s+(.+?)(?:[,.]|$)",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not found:
        return None, None
    return (
        " ".join(found.group(1).strip().split()),
        " ".join(found.group(2).strip().split()),
    )


def _canonical_key_map(field_definitions: list[dict[str, Any]] | None) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for field in field_definitions or []:
        candidates = [field.get("name"), field.get("label"), *(field.get("aliases") or [])]
        for candidate in candidates:
            if not candidate:
                continue
            normalized = candidate.strip().lower()
            normalized = re.sub(r"[^a-z0-9]+", "_", normalized).strip("_")
            if normalized:
                mapping[normalized] = field["name"]
    return mapping


def _extract_key_values(text: str, *, field_definitions: list[dict[str, Any]] | None = None) -> dict[str, str]:
    values: dict[str, str] = {}
    key_map = _canonical_key_map(field_definitions)
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        normalized_key = re.sub(r"[^a-z0-9]+", "_", key.strip().lower()).strip("_")
        normalized_key = key_map.get(normalized_key, normalized_key)
        clean_value = " ".join(value.strip(" ,").split())
        if normalized_key and clean_value:
            values[normalized_key] = clean_value
    return values


def _default_value(key: str, doc_type: str) -> str:
    normalized = key.lower()
    if "jurisdiction" in normalized:
        return "India"
    if "effective_date" in normalized or "meeting_date" in normalized or "start_date" in normalized:
        return "Date to be inserted"
    if "term" in normalized or "duration" in normalized:
        return "2 years" if "nda" in doc_type.lower() else "11 months"
    if "purpose" in normalized:
        return "evaluation of a potential business relationship"
    if "objective" in normalized:
        return "collaboration between the parties"
    if "responsibilities" in normalized:
        return "Each party will perform its responsibilities in good faith and coordinate on agreed milestones."
    if "attendees" in normalized:
        return "Attendees to be recorded"
    if "agenda" in normalized:
        return "Agenda to be recorded"
    if "decisions" in normalized:
        return "Decisions to be recorded"
    if "action_items" in normalized:
        return "Action items to be recorded"
    if "ip_description" in normalized:
        return "Intellectual property described by the parties"
    if "consideration" in normalized:
        return "Consideration agreed by the parties"
    if "compensation" in normalized:
        return "Compensation agreed by the parties"
    if "work_location" in normalized or "location" in normalized:
        return "Work location to be confirmed"
    if "rent_amount" in normalized:
        return "To be agreed by the parties"
    if "security_deposit" in normalized:
        return "To be agreed by the parties"
    if "property_address" in normalized:
        return "Property address to be provided"
    if "termination_notice_days" in normalized:
        return "30"
    if "special_clauses" in normalized:
        return "None."
    # ── Startup-focused default values ─────────────────────────────────────
    if "equity_split" in normalized:
        return "To be agreed between the founders"
    if "vesting_schedule" in normalized:
        return "4-year vesting with 1-year cliff"
    if "roles_responsibilities" in normalized:
        return "To be defined by the Board"
    if "investment_amount" in normalized:
        return "To be agreed"
    if "pre_money_valuation" in normalized:
        return "To be agreed"
    if "number_of_options" in normalized:
        return "To be determined by the Board"
    if "exercise_price" in normalized:
        return "Fair Market Value as on Grant Date"
    if "cliff_period" in normalized:
        return "1 year"
    if "exercise_period" in normalized:
        return "10 years from the Grant Date"
    if "cin_number" in normalized:
        return "CIN to be inserted"
    if "registered_office" in normalized:
        return "Registered office address to be inserted"
    if "meeting_time" in normalized:
        return "Time to be inserted"
    if "meeting_venue" in normalized:
        return "Venue to be inserted"
    if "quorum_present" in normalized:
        return "Quorum present as required under the Articles"
    if "chairperson_name" in normalized:
        return "Chairperson to be identified"
    if "resolution_subject" in normalized:
        return "Subject of resolution to be stated"
    if "resolution_text" in normalized:
        return "Resolution text to be drafted"
    if "directors_present" in normalized:
        return "Directors present to be listed"
    if "ip_ownership" in normalized:
        return "All IP created during engagement shall vest in the Company"
    if "payment_terms" in normalized:
        return "Net 30 days from invoice date"
    if "partner_one" in normalized or "partner_two" in normalized:
        return key.replace("_", " ").title()
    if "firm_name" in normalized:
        return "Partnership firm name to be inserted"
    if "principal_place" in normalized:
        return "Principal place of business to be inserted"
    if "capital_contributions" in normalized:
        return "Capital contributions to be agreed between partners"
    if "profit_loss_share" in normalized:
        return "Equal shares unless otherwise agreed"
    if "management_roles" in normalized:
        return "Partners shall manage the firm in accordance with mutually agreed roles"
    if "buyer_name" in normalized or "vendor_name" in normalized:
        return key.replace("_", " ").title()
    if "goods_services" in normalized:
        return "Goods or services described by the parties"
    if "service_levels" in normalized:
        return "Service levels and acceptance criteria to be agreed"
    if normalized == "fees":
        return "Fees agreed by the parties"
    if "advisory_scope" in normalized:
        return "Strategic advisory on business and growth matters"
    if "compensation_type" in normalized:
        return "Equity"
    if "equity_percentage" in normalized:
        return "To be agreed"
    if "non_compete_period" in normalized:
        return "12 months"
    if "security_type" in normalized:
        return "Compulsorily Convertible Preference Shares (CCPS)"
    if "liquidation_preference" in normalized:
        return "1x non-participating"
    if "anti_dilution" in normalized:
        return "Broad-based weighted average"
    if "board_seats" in normalized:
        return "1 investor nominee director"
    if "esop_pool_size" in normalized:
        return "10% of fully diluted share capital"
    if "conditions_precedent" in normalized:
        return "Satisfactory due diligence, definitive agreements"
    if "exclusivity_period" in normalized:
        return "60 days"
    if "lock_in_period" in normalized:
        return "1 year from listing or as per SEBI guidelines"
    if "grant_date" in normalized:
        return "Date to be inserted"
    if "board_composition" in normalized:
        return "To be agreed between shareholders"
    if "reserved_matters" in normalized:
        return "As per Schedule attached"
    if "transfer_restrictions" in normalized:
        return "Subject to ROFR and board approval"
    if "drag_tag_rights" in normalized:
        return "Standard drag-along and tag-along provisions"
    if "dividend_policy" in normalized:
        return "At the discretion of the Board"
    if "information_rights" in normalized:
        return "Quarterly financial reports, annual audited statements"
    if "shareholder_1_shareholding" in normalized:
        return "To be stated"
    if "shareholder_2_shareholding" in normalized:
        return "To be stated"
    if "further_assurances" in normalized:
        return "The Assignor shall execute all further documents as reasonably required"
    if "representations" in normalized:
        return "Standard representations and warranties"
    if "founder_exit_terms" in normalized:
        return "Subject to vesting schedule and board approval"
    if "decision_making" in normalized:
        return "Majority vote of founders for ordinary matters, unanimity for reserved matters"
    if "ip_assignment_scope" in normalized:
        return "All IP created by founders prior to and during engagement"
    # ── End startup-focused default values ─────────────────────────────────
    return key.replace("_", " ").title()


def extract_document_data(
    messages: Sequence[BaseMessage],
    required_schema: dict[str, Any],
    document_type: str,
    current_data: dict[str, Any] | None = None,
    field_definitions: list[dict[str, Any]] | None = None,
    *,
    fill_defaults: bool = True,
) -> dict[str, Any]:
    text = "\n".join(str(message.content or "") for message in messages[-5:])
    data = {**_extract_key_values(text, field_definitions=field_definitions), **dict(current_data or {})}

    first_party, second_party = _extract_party_pair(text)
    doc_type_normalized = document_type.lower()

    if "nda" in doc_type_normalized:
        data.setdefault("disclosing_party", first_party or _match(r"disclosing party[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("receiving_party", second_party or _match(r"receiving party[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("purpose", _match(r"(?:purpose|for)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault(
            "confidential_information",
            _match(r"(?:confidential information|information shared)[:\s]+(.+?)(?:[.]|$)", text),
        )
        data.setdefault("permitted_use", _match(r"(?:permitted use|use)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "termination_notice_days",
            _match(r"(?:termination notice days|notice period)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("special_clauses", _match(r"(?:special clauses|special clause)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "minutes" in doc_type_normalized:
        data.setdefault("meeting_title", _match(r"(?:meeting title|title|subject)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("meeting_date", _match(r"(?:meeting date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("attendees", _match(r"(?:attendees|participants)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("agenda", _match(r"(?:agenda)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("decisions", _match(r"(?:decisions)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("action_items", _match(r"(?:action items|actions)[:\s]+(.+?)(?:[.]|$)", text))
    elif "memorandum" in doc_type_normalized:
        data.setdefault("party_one", first_party or _match(r"(?:party one|first party)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("party_two", second_party or _match(r"(?:party two|second party)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("objective", _match(r"(?:objective|purpose)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("responsibilities", _match(r"(?:responsibilities|obligations)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "ip assignment" in doc_type_normalized:
        data.setdefault("assignor", first_party or _match(r"(?:assignor)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("assignee", second_party or _match(r"(?:assignee)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("ip_description", _match(r"(?:ip description|intellectual property|ip)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("consideration", _match(r"(?:consideration|payment)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "employment" in doc_type_normalized or "offer letter" in doc_type_normalized:
        data.setdefault("employer_name", _match(r"(?:company|company name|employer)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("employee_name", _match(r"(?:candidate|candidate name|employee)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("designation", _match(r"(?:role|designation|position)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("employment_start_date", _match(r"(?:start date|joining date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("compensation", _match(r"(?:compensation|salary|ctc)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("work_location", _match(r"(?:location|work location)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("duties", _match(r"(?:duties|responsibilities)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "termination_notice_days",
            _match(r"(?:termination notice days|notice period)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("special_clauses", _match(r"(?:special clauses|special clause)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "service" in doc_type_normalized:
        data.setdefault("client_name", first_party or _match(r"(?:client)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "service_provider_name",
            second_party or _match(r"(?:service provider|consultant|vendor)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "services_description",
            _match(r"(?:services|services description|scope of work)[:\s]+(.+?)(?:[.]|$)", text),
        )
        data.setdefault("deliverables", _match(r"(?:deliverables|milestones)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("service_fees", _match(r"(?:fees|payment|consideration)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "termination_notice_days",
            _match(r"(?:termination notice days|notice period)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("special_clauses", _match(r"(?:special clauses|special clause)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "partnership" in doc_type_normalized:
        data.setdefault("partner_one", first_party or _match(r"(?:partner 1|partner one|first partner)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("partner_two", second_party or _match(r"(?:partner 2|partner two|second partner)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("firm_name", _match(r"(?:firm|firm name|partnership firm)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("business_purpose", _match(r"(?:business purpose|purpose|business)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("principal_place", _match(r"(?:principal place|place of business|office|location)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("capital_contributions", _match(r"(?:capital contributions|capital|contribution)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("profit_loss_share", _match(r"(?:profit loss share|profit share|loss share|sharing ratio)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("management_roles", _match(r"(?:management roles|roles|responsibilities)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "termination_notice_days",
            _match(r"(?:termination notice days|dissolution notice|notice period)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("special_clauses", _match(r"(?:special clauses|special clause)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "vendor" in doc_type_normalized or "supplier" in doc_type_normalized:
        data.setdefault("buyer_name", first_party or _match(r"(?:buyer|customer|client)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("vendor_name", second_party or _match(r"(?:vendor|supplier)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("goods_services", _match(r"(?:goods services|goods or services|services|supplies|scope)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("service_levels", _match(r"(?:service levels|sla|quality standards|acceptance criteria)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("fees", _match(r"(?:fees|pricing|price|consideration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("payment_terms", _match(r"(?:payment terms|payment schedule|billing)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "termination_notice_days",
            _match(r"(?:termination notice days|notice period)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("special_clauses", _match(r"(?:special clauses|special clause)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "rent" in doc_type_normalized:
        data.setdefault("landlord_name", first_party or _match(r"landlord[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("tenant_name", second_party or _match(r"tenant[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("property_address", _match(r"(?:property|address|premises)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("rent_amount", _match(r"(?:rent|monthly rent)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("security_deposit", _match(r"(?:deposit|security deposit)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "maintenance_responsibility",
            _match(r"(?:maintenance|maintenance responsibility|utilities)[:\s]+(.+?)(?:[.]|$)", text),
        )
        data.setdefault("term", _match(r"(?:term|duration|tenancy)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "termination_notice_days",
            _match(r"(?:termination notice days|notice period)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("special_clauses", _match(r"(?:special clauses|special clause)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|city|state|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    # ── Startup-focused extraction blocks ──────────────────────────────────
    elif "co-founder" in doc_type_normalized or "founders" in doc_type_normalized:
        data.setdefault("founder_1_name", first_party or _match(r"(?:founder 1|first founder)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("founder_2_name", second_party or _match(r"(?:founder 2|second founder)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("company_name", _match(r"(?:company|company name|startup)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("business_purpose", _match(r"(?:business purpose|purpose|business)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("equity_split", _match(r"(?:equity split|equity|shareholding)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("vesting_schedule", _match(r"(?:vesting schedule|vesting)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("roles_responsibilities", _match(r"(?:roles|responsibilities|roles and responsibilities)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("ip_assignment_scope", _match(r"(?:ip assignment|ip scope|intellectual property)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("founder_exit_terms", _match(r"(?:exit terms|founder exit|exit)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("decision_making", _match(r"(?:decision making|voting|decisions)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("non_compete_period", _match(r"(?:non compete|non-compete|restrictive covenant)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "shareholders" in doc_type_normalized:
        data.setdefault("company_name", _match(r"(?:company|company name)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("shareholder_1_name", first_party or _match(r"(?:shareholder 1|first shareholder)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("shareholder_2_name", second_party or _match(r"(?:shareholder 2|second shareholder)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("shareholder_1_shareholding", _match(r"(?:shareholder 1 shareholding|first shareholder shareholding)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("shareholder_2_shareholding", _match(r"(?:shareholder 2 shareholding|second shareholder shareholding)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("board_composition", _match(r"(?:board composition|board)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("reserved_matters", _match(r"(?:reserved matters|reserved)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("transfer_restrictions", _match(r"(?:transfer restrictions|transfer|rofr)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("drag_tag_rights", _match(r"(?:drag along|tag along|drag.tag)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("dividend_policy", _match(r"(?:dividend policy|dividend)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("information_rights", _match(r"(?:information rights|reporting)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "term sheet" in doc_type_normalized:
        data.setdefault("company_name", _match(r"(?:company|company name|startup)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("investor_name", _match(r"(?:investor|investor name|fund)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("investment_amount", _match(r"(?:investment amount|investment|amount)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("pre_money_valuation", _match(r"(?:pre money valuation|valuation|pre-money)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("security_type", _match(r"(?:security type|instrument|security)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("liquidation_preference", _match(r"(?:liquidation preference|liquidation)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("anti_dilution", _match(r"(?:anti dilution|anti-dilution)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("board_seats", _match(r"(?:board seats|board seat|board representation)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("esop_pool_size", _match(r"(?:esop pool|esop|option pool)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("conditions_precedent", _match(r"(?:conditions precedent|cp|conditions)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("exclusivity_period", _match(r"(?:exclusivity period|exclusivity|lock-up)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("lock_in_period", _match(r"(?:lock in|lock-in|lock in period)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "advisory" in doc_type_normalized:
        data.setdefault("company_name", _match(r"(?:company|company name|startup)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("advisor_name", first_party or _match(r"(?:advisor|advisor name|mentor)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("advisory_scope", _match(r"(?:advisory scope|scope|engagement scope)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("compensation_type", _match(r"(?:compensation type|compensation|remuneration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("equity_percentage", _match(r"(?:equity percentage|equity|equity grant)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("vesting_schedule", _match(r"(?:vesting schedule|vesting)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration|advisory period)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("non_compete_period", _match(r"(?:non compete|non-compete|restrictive covenant)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "esop" in doc_type_normalized or "stock option" in doc_type_normalized:
        data.setdefault("company_name", _match(r"(?:company|company name)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("employee_name", _match(r"(?:employee|employee name|grantee)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("number_of_options", _match(r"(?:number of options|options granted|number of shares)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("exercise_price", _match(r"(?:exercise price|strike price)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("vesting_schedule", _match(r"(?:vesting schedule|vesting)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("cliff_period", _match(r"(?:cliff period|cliff)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("exercise_period", _match(r"(?:exercise period|exercise window)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("grant_date", _match(r"(?:grant date|date of grant)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "board resolution" in doc_type_normalized:
        data.setdefault("company_name", _match(r"(?:company|company name)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("cin_number", _match(r"(?:cin|cin number|corporate identity)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("registered_office", _match(r"(?:registered office|office address)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("meeting_date", _match(r"(?:meeting date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("meeting_time", _match(r"(?:meeting time|time)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("meeting_venue", _match(r"(?:meeting venue|venue|place)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("quorum_present", _match(r"(?:quorum|quorum present)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("chairperson_name", _match(r"(?:chairperson|chairperson name|chairman)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("directors_present", _match(r"(?:directors present|directors|board members)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("resolution_subject", _match(r"(?:resolution subject|subject|resolution title)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("resolution_text", _match(r"(?:resolution text|resolution|resolved that)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    elif "consultancy" in doc_type_normalized:
        data.setdefault("company_name", _match(r"(?:company|company name|client)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("consultant_name", first_party or _match(r"(?:consultant|consultant name|advisor)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("scope_of_work", _match(r"(?:scope of work|scope|engagement scope)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("deliverables", _match(r"(?:deliverables|milestones)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("consideration", _match(r"(?:consideration|fees|payment)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("payment_terms", _match(r"(?:payment terms|payment schedule|billing)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("ip_ownership", _match(r"(?:ip ownership|intellectual property|ip)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "termination_notice_days",
            _match(r"(?:termination notice days|notice period)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))
    # ── End startup-focused extraction blocks ──────────────────────────────
    elif "custom" in doc_type_normalized or "contract" in doc_type_normalized:
        data.setdefault("contract_type", _match(r"(?:contract type|agreement type|document type)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("party_one", first_party or _match(r"(?:party one|first party)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("party_two", second_party or _match(r"(?:party two|second party)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("effective_date", _match(r"(?:effective date|date)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault("scope_of_work", _match(r"(?:scope|scope of work|subject matter)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("commercial_terms", _match(r"(?:commercial terms|fees|consideration|payment terms)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("term", _match(r"(?:term|duration)[:\s]+(.+?)(?:[,.]|$)", text))
        data.setdefault(
            "termination_notice_days",
            _match(r"(?:termination notice days|notice period)[:\s]+(.+?)(?:[,.]|$)", text),
        )
        data.setdefault("special_clauses", _match(r"(?:special clauses|special clause)[:\s]+(.+?)(?:[.]|$)", text))
        data.setdefault("jurisdiction", _match(r"(?:jurisdiction|governed by|law of)[:\s]+(.+?)(?:[,.]|$)", text))

    if fill_defaults:
        for key in required_schema:
            if not data.get(key):
                data[key] = _default_value(key, document_type)

    return data


def fallback_general_response(text: str) -> str:
    if text.strip().lower() in {"hi", "hello", "hey"}:
        return (
            "Hello. I can help with general Indian legal information and can generate MVP legal drafts "
            "such as an NDA or rent agreement. Try: create NDA."
        )
    return (
        "I can help with general Indian legal information. I am using the local fallback engine for this response. "
        "For document drafting, say something like "
        "'create NDA' or 'draft rent agreement'. For formal advice, please consult a licensed advocate."
    )
