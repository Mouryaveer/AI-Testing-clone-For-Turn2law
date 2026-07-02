from app.agents.nodes.clause import select_clauses


def test_nda_clause_plan_uses_formal_section_order() -> None:
    result = select_clauses(
        {
            "template_slug": "nda",
            "jurisdiction": "India",
            "extracted_data": {
                "effective_date": "24-04-2026",
                "disclosing_party": "Acme Private Limited",
                "receiving_party": "Beta Labs LLP",
                "purpose": "evaluating a proposed investment",
                "confidential_information": "product roadmap and pricing strategy",
                "permitted_use": "solely for internal diligence",
                "term": "3 years",
                "termination_notice_days": "15",
                "special_clauses": "injunctive relief shall be available",
                "jurisdiction": "India",
            },
        }
    )

    headings = [section["heading"] for section in result["clause_plan"]]
    assert headings == [
        "Parties",
        "Definitions",
        "Obligations",
        "Confidentiality",
        "Term and Termination",
        "Governing Law",
        "Miscellaneous",
        "Signatures",
    ]


def test_nda_party_section_uses_names_and_purpose() -> None:
    result = select_clauses(
        {
            "template_slug": "nda",
            "jurisdiction": "India",
            "extracted_data": {
                "effective_date": "24-04-2026",
                "disclosing_party": "Acme Private Limited",
                "receiving_party": "Beta Labs LLP",
                "purpose": "evaluating a proposed investment",
                "confidential_information": "product roadmap and pricing strategy",
                "permitted_use": "solely for internal diligence",
                "term": "3 years",
                "termination_notice_days": "15",
                "special_clauses": "injunctive relief shall be available",
                "jurisdiction": "India",
            },
        }
    )

    parties_text = result["clause_plan"][0]["paragraphs"][0]
    assert "24-04-2026" in parties_text
    assert "Acme Private Limited" in parties_text
    assert "Beta Labs LLP" in parties_text
    assert "evaluating a proposed investment" in parties_text
