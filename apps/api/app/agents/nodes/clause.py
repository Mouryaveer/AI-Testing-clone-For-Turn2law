from __future__ import annotations

from app.agents.state import AgentState


def _section(heading: str, *paragraphs: str, numbered: bool = True) -> dict[str, object]:
    return {
        "heading": heading,
        "paragraphs": [paragraph.strip() for paragraph in paragraphs if paragraph and paragraph.strip()],
        "numbered": numbered,
    }


def _special_clause_text(value: str | None) -> str:
    clean = (value or "").strip()
    if not clean or clean.lower() in {"none", "none.", "n/a", "na"}:
        return "No special negotiated clauses have been identified beyond the standard terms of this Agreement."
    return f"The Parties have additionally agreed to the following negotiated clause(s): {clean}"


def _signature_block(*, left_label: str, left_party: str, right_label: str, right_party: str) -> str:
    return (
        f"{left_label}: {left_party}<br/>"
        "Signature: __________________________<br/>"
        "Name: __________________________<br/>"
        "Date: __________________________<br/><br/>"
        f"{right_label}: {right_party}<br/>"
        "Signature: __________________________<br/>"
        "Name: __________________________<br/>"
        "Date: __________________________"
    )


def select_clauses(state: AgentState) -> dict:
    data = state.get("extracted_data", {})
    slug = state.get("template_slug") or ""
    jurisdiction = data.get("jurisdiction") or state.get("jurisdiction") or "India"
    notice_days = str(data.get("termination_notice_days") or "30")

    if slug == "nda":
        disclosing_party = data.get("disclosing_party") or "the Disclosing Party"
        receiving_party = data.get("receiving_party") or "the Receiving Party"
        purpose = data.get("purpose") or "evaluating a potential business relationship"
        confidential_information = data.get("confidential_information") or "business, commercial, technical, and operational information disclosed in connection with the Purpose"
        permitted_use = data.get("permitted_use") or "strictly for the Purpose and no other purpose"
        term = data.get("term") or "3 years"
        effective_date = data.get("effective_date") or "the Effective Date stated by the Parties"
        special_clauses = data.get("special_clauses")

        clause_plan = [
            _section(
                "Parties",
                (
                    f"This Non-Disclosure Agreement is made and entered into on {effective_date} by and between "
                    f"{disclosing_party} and {receiving_party}. The Parties wish to exchange certain confidential information "
                    f"for the limited purpose of {purpose}."
                ),
            ),
            _section(
                "Definitions",
                (
                    "\"Confidential Information\" means all non-public, proprietary, commercial, financial, technical, or strategic "
                    f"information disclosed by {disclosing_party} to {receiving_party}, including {confidential_information}, whether "
                    "shared in oral, written, digital, visual, or any other form."
                ),
            ),
            _section(
                "Obligations",
                (
                    f"{receiving_party} shall use the Confidential Information {permitted_use}, protect it with reasonable care, "
                    "and shall not disclose it to any third party except to authorized representatives who have a need to know "
                    "and are bound by obligations no less protective than those contained herein."
                ),
                "The receiving party shall not copy, reverse engineer, exploit, or use the Confidential Information for any competing or unauthorized purpose.",
            ),
            _section(
                "Confidentiality",
                (
                    "The confidentiality obligations under this Agreement apply to all Confidential Information disclosed in connection with the Purpose, "
                    "except information that becomes public without breach, was lawfully known before disclosure, is independently developed without reference "
                    "to the Confidential Information, or is required to be disclosed by law after giving prior notice where legally permissible."
                ),
            ),
            _section(
                "Term and Termination",
                (
                    f"This Agreement shall remain in force for {term}, unless terminated earlier by either Party on {notice_days} days' prior written notice."
                ),
                "Upon termination or written demand, the receiving party shall promptly cease use of the Confidential Information and return or securely destroy all copies, subject to any mandatory record-retention obligations.",
            ),
            _section(
                "Governing Law",
                f"This Agreement shall be governed by and construed in accordance with the laws in force in {jurisdiction}, and the competent courts of that jurisdiction shall have authority over disputes unless the Parties agree to another dispute-resolution mechanism in writing.",
            ),
            _section(
                "Miscellaneous",
                "This Agreement constitutes the entire understanding between the Parties in relation to the subject matter and may be amended only by a written instrument signed by both Parties.",
                "If any provision is held unenforceable, the remaining provisions shall continue in full force to the maximum extent permitted by law.",
                _special_clause_text(special_clauses),
            ),
            _section(
                "Signatures",
                "The Parties have executed this Agreement by their duly authorized representatives.",
                _signature_block(
                    left_label="Disclosing Party",
                    left_party=disclosing_party,
                    right_label="Receiving Party",
                    right_party=receiving_party,
                ),
            ),
        ]
    elif slug == "employment-agreement":
        employer = data.get("employer_name") or "the Employer"
        employee = data.get("employee_name") or "the Employee"
        designation = data.get("designation") or "the agreed role"
        start_date = data.get("employment_start_date") or "the agreed start date"
        work_location = data.get("work_location") or "the notified work location"
        compensation = data.get("compensation") or "the compensation agreed in writing"
        duties = data.get("duties") or "the duties reasonably assigned for the role"
        term = data.get("term") or "ongoing until terminated in accordance with this Agreement"
        special_clauses = data.get("special_clauses")

        clause_plan = [
            _section(
                "Parties",
                f"This Employment Agreement is entered into between {employer} and {employee}, under which {employee} shall serve {employer} as {designation} with effect from {start_date}.",
            ),
            _section(
                "Definitions",
                "For the purposes of this Agreement, 'Confidential Information' includes all non-public business, personnel, customer, technology, and commercial information of the Employer, and 'Company Property' includes all assets, data, systems, and materials entrusted to the Employee.",
            ),
            _section(
                "Obligations",
                f"The Employee shall perform the duties of {designation} diligently, comply with lawful policies and directions, and discharge the following key responsibilities: {duties}.",
                f"The Employee's primary work location shall be {work_location}, subject to lawful changes notified by the Employer.",
            ),
            _section(
                "Confidentiality",
                "The Employee shall maintain confidentiality regarding the Employer's Confidential Information during employment and thereafter, and shall not misuse or disclose such information except as required for legitimate employment purposes or by law.",
            ),
            _section(
                "Term and Termination",
                f"The employment shall continue for {term}. Either Party may terminate this Agreement by giving {notice_days} days' prior written notice, subject to applicable labour law, payment of dues, handover requirements, and any lawful disciplinary process.",
                f"The Employer shall pay compensation to the Employee as follows: {compensation}.",
            ),
            _section(
                "Governing Law",
                f"This Agreement shall be governed by the laws applicable in {jurisdiction}.",
            ),
            _section(
                "Miscellaneous",
                "All intellectual property, work product, and materials created in the course of employment shall vest as provided by applicable law and valid contractual terms.",
                _special_clause_text(special_clauses),
            ),
            _section(
                "Signatures",
                "The Parties sign below to confirm their acceptance of the terms of this Employment Agreement.",
                _signature_block(
                    left_label="Employer",
                    left_party=employer,
                    right_label="Employee",
                    right_party=employee,
                ),
            ),
        ]
    elif slug == "service-agreement":
        client = data.get("client_name") or "the Client"
        provider = data.get("service_provider_name") or "the Service Provider"
        effective_date = data.get("effective_date") or "the Effective Date stated by the Parties"
        services = data.get("services_description") or "the services agreed in writing"
        deliverables = data.get("deliverables") or "the agreed deliverables and milestones"
        fees = data.get("service_fees") or "the fees agreed by the Parties"
        term = data.get("term") or "the agreed term"
        special_clauses = data.get("special_clauses")

        clause_plan = [
            _section(
                "Parties",
                f"This Service Agreement is made effective from {effective_date} between {client} and {provider} for the provision of professional services.",
            ),
            _section(
                "Definitions",
                "The term 'Services' means the professional, consulting, development, implementation, or support services described in this Agreement. 'Deliverables' means the outputs, work product, documents, software, reports, or milestones to be supplied under this Agreement.",
            ),
            _section(
                "Obligations",
                f"The Service Provider shall perform the following Services: {services}.",
                f"The Service Provider shall deliver the following Deliverables: {deliverables}.",
                "The Client shall provide reasonable cooperation, approvals, access, and inputs needed for timely performance.",
            ),
            _section(
                "Confidentiality",
                "Each Party shall keep confidential any non-public information received from the other Party in connection with this Agreement and shall use such information only for performance, administration, or enforcement of this Agreement.",
            ),
            _section(
                "Term and Termination",
                f"This Agreement shall remain in effect for {term} unless terminated earlier in accordance with this clause.",
                f"Either Party may terminate this Agreement on {notice_days} days' prior written notice, subject to payment of accrued fees, transition obligations, and any cure rights expressly agreed between the Parties.",
                f"The consideration payable for the Services shall be {fees}.",
            ),
            _section(
                "Governing Law",
                f"This Agreement shall be governed by the laws applicable in {jurisdiction}.",
            ),
            _section(
                "Miscellaneous",
                "This Agreement represents the entire agreement between the Parties concerning the Services and may be modified only by a written amendment signed by both Parties.",
                _special_clause_text(special_clauses),
            ),
            _section(
                "Signatures",
                "The Parties have executed this Service Agreement through their authorized signatories.",
                _signature_block(
                    left_label="Client",
                    left_party=client,
                    right_label="Service Provider",
                    right_party=provider,
                ),
            ),
        ]
    elif slug == "rental-agreement":
        landlord = data.get("landlord_name") or "the Landlord"
        tenant = data.get("tenant_name") or "the Tenant"
        property_address = data.get("property_address") or "the premises identified by the Parties"
        lease_start_date = data.get("lease_start_date") or "the agreed commencement date"
        term = data.get("term") or "11 months"
        rent_amount = data.get("rent_amount") or "the rent agreed by the Parties"
        security_deposit = data.get("security_deposit") or "the deposit agreed by the Parties"
        maintenance = data.get("maintenance_responsibility") or "as allocated between the Parties in writing"
        special_clauses = data.get("special_clauses")

        clause_plan = [
            _section(
                "Parties",
                f"This Rental Agreement is entered into between {landlord} and {tenant} in respect of the premises situated at {property_address}.",
            ),
            _section(
                "Definitions",
                "The term 'Premises' means the property described in this Agreement together with fixtures and access reasonably intended for use by the Tenant. 'Rent' includes recurring monthly consideration excluding separately recoverable utilities or charges unless expressly stated otherwise.",
            ),
            _section(
                "Obligations",
                f"The tenancy shall commence on {lease_start_date} and the Tenant shall occupy the Premises only for lawful purposes during the agreed term.",
                f"The monthly rent shall be {rent_amount}, and the Tenant shall pay the same in the manner and on the due dates agreed by the Parties.",
                f"Maintenance and utility responsibilities shall be allocated as follows: {maintenance}.",
            ),
            _section(
                "Term and Termination",
                f"This tenancy shall continue for {term} unless terminated earlier in accordance with this Agreement.",
                f"Either Party may terminate the tenancy by giving {notice_days} days' prior written notice, subject to settlement of outstanding dues, handover of possession, and compliance with applicable tenancy law.",
                f"The Tenant shall maintain a refundable security deposit of {security_deposit}, subject to lawful deductions for damage, unpaid dues, or other agreed liabilities.",
            ),
            _section(
                "Governing Law",
                f"This Agreement shall be governed by the laws applicable in {jurisdiction}.",
            ),
            _section(
                "Miscellaneous",
                "No waiver, amendment, or transfer of rights under this Agreement shall be effective unless recorded in writing and signed by the relevant Party or Parties.",
                _special_clause_text(special_clauses),
            ),
            _section(
                "Signatures",
                "The Parties sign below in acknowledgment of the agreed tenancy terms.",
                _signature_block(
                    left_label="Landlord",
                    left_party=landlord,
                    right_label="Tenant",
                    right_party=tenant,
                ),
            ),
        ]
    elif slug == "partnership-agreement":
        partner_one = data.get("partner_one") or "Partner One"
        partner_two = data.get("partner_two") or "Partner Two"
        firm_name = data.get("firm_name") or "the Partnership Firm"
        purpose = data.get("business_purpose") or "the lawful business agreed by the Partners"
        principal_place = data.get("principal_place") or "the principal place of business agreed by the Partners"
        capital = data.get("capital_contributions") or "the capital contributions agreed between the Partners"
        share = data.get("profit_loss_share") or "equal shares unless otherwise agreed"
        roles = data.get("management_roles") or "management roles agreed between the Partners"
        effective_date = data.get("effective_date") or "the Effective Date stated by the Partners"
        term = data.get("term") or "at will until dissolved"
        special_clauses = data.get("special_clauses")

        clause_plan = [
            _section("Parties", f"This Partnership Agreement is made effective from {effective_date} between {partner_one} and {partner_two} for carrying on business under the name {firm_name}."),
            _section("Business and Place", f"The Firm shall carry on the business of {purpose} from {principal_place} and such other places as the Partners may mutually decide."),
            _section("Capital and Profit Sharing", f"The Partners shall contribute capital as follows: {capital}. Profits and losses shall be shared as follows: {share}."),
            _section("Management and Authority", f"The Partners shall manage the Firm in accordance with the following allocation of roles: {roles}. No Partner shall bind the Firm outside the ordinary course of business without consent of the other Partner."),
            _section("Books, Banking, and Accounts", "Proper books of account shall be maintained for the Firm, bank accounts shall be operated as mutually authorized, and annual accounts shall be prepared and approved by the Partners."),
            _section("Term and Dissolution", f"The Partnership shall continue for {term}. A Partner may seek retirement or dissolution by giving {notice_days} days' written notice, subject to settlement of accounts and applicable provisions of the Indian Partnership Act, 1932."),
            _section("Governing Law", f"This Agreement shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", "Admission of new partners, transfer of partnership interest, and material business changes require prior written consent of all Partners.", _special_clause_text(special_clauses)),
            _section("Signatures", "The Partners sign below to confirm the terms of this Partnership Agreement.", _signature_block(left_label="Partner One", left_party=partner_one, right_label="Partner Two", right_party=partner_two)),
        ]
    elif slug == "vendor-agreement":
        buyer = data.get("buyer_name") or "the Buyer"
        vendor = data.get("vendor_name") or "the Vendor"
        effective_date = data.get("effective_date") or "the Effective Date stated by the Parties"
        goods_services = data.get("goods_services") or "the goods or services agreed by the Parties"
        service_levels = data.get("service_levels") or "the quality standards, service levels, and acceptance criteria agreed in writing"
        fees = data.get("fees") or "the fees agreed by the Parties"
        payment_terms = data.get("payment_terms") or "the payment terms agreed by the Parties"
        term = data.get("term") or "the agreed term"
        special_clauses = data.get("special_clauses")

        clause_plan = [
            _section("Parties", f"This Vendor Agreement is made effective from {effective_date} between {buyer} and {vendor}."),
            _section("Scope of Supply", f"The Vendor shall supply the following goods and/or services: {goods_services}."),
            _section("Service Levels and Acceptance", f"The Vendor shall comply with the following service levels, quality standards, and acceptance requirements: {service_levels}. The Buyer may reject non-conforming supplies in accordance with this Agreement."),
            _section("Fees and Payment", f"The fees or pricing shall be {fees}. Payment shall be made as follows: {payment_terms}, subject to valid invoices and applicable taxes."),
            _section("Indemnity and Liability", "The Vendor shall indemnify the Buyer against third-party claims arising from infringement, negligence, wilful misconduct, regulatory non-compliance, or breach of confidentiality, subject to any agreed liability cap."),
            _section("Term and Termination", f"This Agreement shall continue for {term}. Either Party may terminate by giving {notice_days} days' prior written notice, subject to accrued payment, transition, return of materials, and surviving obligations."),
            _section("Governing Law", f"This Agreement shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", "Confidentiality, data protection, audit rights, assignment restrictions, and force majeure shall apply to the extent relevant to the supply arrangement.", _special_clause_text(special_clauses)),
            _section("Signatures", "The Parties have executed this Vendor Agreement through authorized signatories.", _signature_block(left_label="Buyer", left_party=buyer, right_label="Vendor", right_party=vendor)),
        ]
    elif slug == "founders-agreement":
        founder_one = data.get("founder_1_name") or "Founder One"
        founder_two = data.get("founder_2_name") or "Founder Two"
        company = data.get("company_name") or "the Company"
        purpose = data.get("business_purpose") or "the agreed startup business"
        equity = data.get("equity_split") or "the equity split agreed by the founders"
        vesting = data.get("vesting_schedule") or "the vesting schedule approved by the founders"
        roles = data.get("roles_responsibilities") or "roles and responsibilities agreed between the founders"
        ip_scope = data.get("ip_assignment_scope") or "all business-related intellectual property"
        decision_making = data.get("decision_making") or "the agreed decision-making process"
        exit_terms = data.get("founder_exit_terms") or "the founder exit terms agreed in writing"
        special_clauses = data.get("special_clauses")
        clause_plan = [
            _section("Founders and Company", f"{founder_one} and {founder_two} agree to collaborate in relation to {company} for the business purpose of {purpose}."),
            _section("Equity and Vesting", f"Founder equity shall be allocated as follows: {equity}. Equity shall vest according to: {vesting}."),
            _section("Roles and Decisions", f"The founders' roles are: {roles}. Reserved matters and ordinary decisions shall follow: {decision_making}."),
            _section("Intellectual Property", f"Each founder shall assign to {company} the following business-related IP: {ip_scope}."),
            _section("Exit and Termination", f"Founder exits, good-leaver and bad-leaver treatment, and transfer restrictions shall follow: {exit_terms}. Either founder may initiate termination mechanics with {notice_days} days' notice where applicable."),
            _section("Governing Law", f"This Agreement shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", _special_clause_text(special_clauses)),
            _section("Signatures", "The founders sign below to confirm this arrangement.", _signature_block(left_label="Founder One", left_party=founder_one, right_label="Founder Two", right_party=founder_two)),
        ]
    elif slug == "shareholders-agreement":
        company = data.get("company_name") or "the Company"
        shareholder_one = data.get("shareholder_1_name") or "Shareholder One"
        shareholder_two = data.get("shareholder_2_name") or "Shareholder Two"
        sh_one = data.get("shareholder_1_shareholding") or "Shareholder One's shareholding"
        sh_two = data.get("shareholder_2_shareholding") or "Shareholder Two's shareholding"
        board = data.get("board_composition") or "the board composition agreed by the shareholders"
        reserved = data.get("reserved_matters") or "reserved matters agreed in writing"
        transfers = data.get("transfer_restrictions") or "ROFR, transfer, and approval restrictions"
        drag_tag = data.get("drag_tag_rights") or "drag-along and tag-along rights"
        special_clauses = data.get("special_clauses")
        clause_plan = [
            _section("Company and Shareholders", f"This Shareholders Agreement governs the relationship between {shareholder_one}, {shareholder_two}, and {company}."),
            _section("Shareholding", f"The current shareholding is: {shareholder_one}: {sh_one}; {shareholder_two}: {sh_two}."),
            _section("Governance", f"The Board shall be constituted as follows: {board}. Reserved matters require approvals as follows: {reserved}."),
            _section("Transfers and Exit Rights", f"Share transfers are subject to: {transfers}. Exit rights include: {drag_tag}."),
            _section("Information and Dividends", f"Information rights shall be: {data.get('information_rights') or 'as agreed by the shareholders'}. Dividend policy shall be: {data.get('dividend_policy') or 'as determined by the Board subject to law'}."),
            _section("Governing Law", f"This Agreement shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", _special_clause_text(special_clauses)),
            _section("Signatures", "The shareholders sign below to confirm this Agreement.", _signature_block(left_label="Shareholder One", left_party=shareholder_one, right_label="Shareholder Two", right_party=shareholder_two)),
        ]
    elif slug == "term-sheet":
        company = data.get("company_name") or "the Company"
        investor = data.get("investor_name") or "the Investor"
        amount = data.get("investment_amount") or "the proposed investment amount"
        valuation = data.get("pre_money_valuation") or "the agreed pre-money valuation"
        security = data.get("security_type") or "the investment security agreed by the parties"
        special_clauses = data.get("special_clauses")
        clause_plan = [
            _section("Transaction", f"{investor} proposes to invest {amount} in {company} at a pre-money valuation of {valuation}."),
            _section("Security and Economics", f"The proposed security shall be {security}. Liquidation preference: {data.get('liquidation_preference') or 'as agreed'}. Anti-dilution: {data.get('anti_dilution') or 'as agreed'}."),
            _section("Governance Rights", f"Board seats: {data.get('board_seats') or 'as agreed'}. ESOP pool: {data.get('esop_pool_size') or 'as agreed'}."),
            _section("Conditions and Exclusivity", f"Conditions precedent: {data.get('conditions_precedent') or 'satisfactory due diligence and definitive documents'}. Exclusivity: {data.get('exclusivity_period') or 'as agreed'}."),
            _section("Non-Binding Nature", "Except for confidentiality, exclusivity, costs, governing law, and dispute resolution provisions expressly stated as binding, this term sheet is intended as a non-binding summary of principal terms."),
            _section("Governing Law", f"This Term Sheet shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", _special_clause_text(special_clauses)),
        ]
    elif slug == "advisory-agreement":
        company = data.get("company_name") or "the Company"
        advisor = data.get("advisor_name") or "the Advisor"
        scope = data.get("advisory_scope") or "the advisory scope agreed by the Parties"
        compensation = data.get("compensation_type") or "the agreed compensation"
        equity = data.get("equity_percentage") or "the agreed equity percentage"
        special_clauses = data.get("special_clauses")
        clause_plan = [
            _section("Parties and Appointment", f"{company} appoints {advisor} to provide advisory services."),
            _section("Advisory Scope", f"The Advisor shall provide: {scope}."),
            _section("Compensation and Vesting", f"Compensation type: {compensation}. Equity percentage: {equity}. Vesting: {data.get('vesting_schedule') or 'as agreed'}."),
            _section("Confidentiality and Conflicts", f"The Advisor shall protect confidential information including {data.get('confidentiality_scope') or 'all non-public company information'} and disclose conflicts of interest promptly."),
            _section("Term and Termination", f"The engagement shall continue for {data.get('term') or 'the agreed term'} and may be terminated on {notice_days} days' prior written notice."),
            _section("Governing Law", f"This Agreement shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", _special_clause_text(special_clauses)),
            _section("Signatures", "The Parties sign below to confirm this Advisory Agreement.", _signature_block(left_label="Company", left_party=company, right_label="Advisor", right_party=advisor)),
        ]
    elif slug == "esop-grant-letter":
        company = data.get("company_name") or "the Company"
        employee = data.get("employee_name") or "the Grantee"
        options = data.get("number_of_options") or "the approved number of options"
        clause_plan = [
            _section("Grant", f"{company} grants {options} employee stock options to {employee}, subject to the applicable ESOP plan and Board approval."),
            _section("Exercise and Vesting", f"Exercise price: {data.get('exercise_price') or 'as approved by the Board'}. Vesting: {data.get('vesting_schedule') or 'as approved by the Board'}. Cliff: {data.get('cliff_period') or 'as applicable'}."),
            _section("Exercise Period and Termination", f"Exercise period: {data.get('exercise_period') or 'as per the ESOP plan'}. Termination treatment: {data.get('termination_provisions') or 'as per the ESOP plan'}."),
            _section("Restrictions", f"Lock-in period: {data.get('lock_in_period') or 'as applicable under law and the ESOP plan'}."),
            _section("Governing Law", f"This Grant Letter shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", _special_clause_text(data.get("special_clauses"))),
            _section("Acknowledgment", f"{employee} acknowledges receipt and acceptance of this ESOP Grant Letter."),
        ]
    elif slug == "ip-assignment":
        assignor = data.get("assignor_name") or data.get("assignor") or "the Assignor"
        assignee = data.get("assignee_name") or data.get("assignee") or "the Assignee"
        clause_plan = [
            _section("Parties", f"This IP Assignment Agreement is entered into between {assignor} and {assignee}."),
            _section("Assigned IP", f"The Assignor assigns the following intellectual property: {data.get('ip_description') or 'the intellectual property described by the parties'}."),
            _section("Assignment and Consideration", f"The assignment is absolute, worldwide, and irrevocable to the extent permitted by law, for consideration of {data.get('consideration') or 'the agreed consideration'}."),
            _section("Representations", data.get("representations") or "The Assignor represents that it owns the assigned IP and has authority to transfer it."),
            _section("Further Assurances", data.get("further_assurances") or "The Assignor shall execute further documents reasonably required to perfect the assignment."),
            _section("Governing Law", f"This Agreement shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", _special_clause_text(data.get("special_clauses"))),
            _section("Signatures", "The Parties sign below to confirm this IP assignment.", _signature_block(left_label="Assignor", left_party=assignor, right_label="Assignee", right_party=assignee)),
        ]
    elif slug == "board-resolution":
        company = data.get("company_name") or "the Company"
        subject = data.get("resolution_subject") or "the stated business"
        clause_plan = [
            _section("Company Details", f"{company}, CIN {data.get('cin_number') or 'to be inserted'}, having its registered office at {data.get('registered_office') or 'the registered office of the Company'}."),
            _section("Meeting Details", f"A meeting of the Board was held on {data.get('meeting_date') or 'the meeting date'} at {data.get('meeting_time') or 'the meeting time'} at {data.get('meeting_venue') or 'the meeting venue'}."),
            _section("Quorum and Chair", f"{data.get('quorum_present') or 'The requisite quorum was present'}. {data.get('chairperson_name') or 'The Chairperson'} chaired the meeting."),
            _section("Resolution", f"Subject: {subject}. {data.get('resolution_text') or 'RESOLVED THAT the Board approves the subject matter stated above and authorizes officers to take necessary steps.'}"),
            _section("Directors Present", data.get("directors_present") or "Directors present to be recorded."),
            _section("Authorisations", _special_clause_text(data.get("special_clauses"))),
        ]
    elif slug == "consultancy-agreement":
        company = data.get("company_name") or "the Company"
        consultant = data.get("consultant_name") or "the Consultant"
        clause_plan = [
            _section("Parties and Engagement", f"{company} engages {consultant} as an independent consultant."),
            _section("Scope and Deliverables", f"Scope of work: {data.get('scope_of_work') or 'the agreed consultancy scope'}. Deliverables: {data.get('deliverables') or 'the agreed deliverables'}."),
            _section("Fees and Payment", f"Consideration: {data.get('consideration') or 'the agreed fees'}. Payment terms: {data.get('payment_terms') or 'as agreed by the Parties'}."),
            _section("IP and Confidentiality", f"IP ownership: {data.get('ip_ownership') or 'as agreed by the Parties'}. Confidentiality scope: {data.get('confidentiality_scope') or 'all non-public information shared for the engagement'}."),
            _section("Term and Termination", f"The engagement shall continue for {data.get('term') or 'the agreed term'} and may be terminated on {notice_days} days' prior written notice."),
            _section("Governing Law", f"This Agreement shall be governed by the laws applicable in {jurisdiction}."),
            _section("Miscellaneous", _special_clause_text(data.get("special_clauses"))),
            _section("Signatures", "The Parties sign below to confirm this Consultancy Agreement.", _signature_block(left_label="Company", left_party=company, right_label="Consultant", right_party=consultant)),
        ]
    else:
        contract_type = data.get("contract_type") or state.get("template_name") or "Legal Contract"
        party_one = data.get("party_one") or "Party One"
        party_two = data.get("party_two") or "Party Two"
        effective_date = data.get("effective_date") or "the Effective Date stated by the Parties"
        scope = data.get("scope_of_work") or "the obligations and subject matter agreed by the Parties"
        commercial_terms = data.get("commercial_terms") or "the commercial terms agreed in writing"
        term = data.get("term") or "the agreed term"
        special_clauses = data.get("special_clauses")

        clause_plan = [
            _section(
                "Parties",
                f"This {contract_type} is made effective from {effective_date} between {party_one} and {party_two}.",
            ),
            _section(
                "Definitions",
                "Capitalized terms used in this Agreement shall have the meaning assigned to them in the operative clauses, and references to the Agreement include schedules, annexures, and written amendments signed by the Parties where applicable.",
            ),
            _section(
                "Obligations",
                f"The scope, subject matter, and obligations under this Agreement are as follows: {scope}.",
                f"The commercial and consideration terms are as follows: {commercial_terms}.",
            ),
            _section(
                "Term and Termination",
                f"This Agreement shall remain effective for {term}, unless terminated earlier in accordance with its terms.",
                f"Either Party may terminate this Agreement by giving {notice_days} days' prior written notice, subject to accrued liabilities, continuing obligations, and any agreed cure mechanism.",
            ),
            _section(
                "Governing Law",
                f"This Agreement shall be governed by the laws applicable in {jurisdiction}.",
            ),
            _section(
                "Miscellaneous",
                "The Parties agree that this Agreement records their complete understanding concerning the subject matter and supersedes prior discussions on the same subject to the extent permitted by law.",
                _special_clause_text(special_clauses),
            ),
            _section(
                "Signatures",
                "The Parties have caused this Agreement to be signed by their authorized representatives.",
                _signature_block(
                    left_label="First Party",
                    left_party=party_one,
                    right_label="Second Party",
                    right_party=party_two,
                ),
            ),
        ]

    return {"clause_plan": clause_plan}
