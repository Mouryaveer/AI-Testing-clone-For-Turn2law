from __future__ import annotations

import logging
import os
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import get_logger, log_event
from app.models.core import LegalKnowledge

logger = get_logger(__name__)

# Model for embeddings
EMBEDDING_MODEL = "gemini-embedding-2"


def get_query_embedding(query_text: str) -> list[float] | None:
    """Fetch embeddings from Gemini API. Returns None if disabled or fails."""
    if not settings.use_llm:
        return None

    api_key = settings.google_ai_api_key or os.getenv("GOOGLE_AI_API_KEY")
    if not api_key:
        return None

    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=query_text
        )
        if response and response.embeddings:
            return response.embeddings[0].values
    except Exception as exc:
        log_event(
            logger,
            logging.WARNING,
            "rag_embedding_failed",
            error=str(exc),
            model=EMBEDDING_MODEL
        )
    return None


def cosine_similarity(v1: list[float], v2: list[float]) -> float:
    dot_product = sum(a * b for a, b in zip(v1, v2))
    magnitude_v1 = sum(a * a for a in v1) ** 0.5
    magnitude_v2 = sum(b * b for b in v2) ** 0.5
    if magnitude_v1 * magnitude_v2 == 0:
        return 0.0
    return dot_product / (magnitude_v1 * magnitude_v2)


def keyword_similarity(query_text: str, title: str, content: str) -> float:
    """Calculate simple keyword intersection score as a fallback."""
    query_words = set(re.findall(r"\b\w{3,}\b", query_text.lower()))
    if not query_words:
        return 0.0
    
    target_text = (title + " " + content).lower()
    target_words = set(re.findall(r"\b\w{3,}\b", target_text))
    
    intersection = query_words.intersection(target_words)
    # Give higher weight to matches in the title
    title_words = set(re.findall(r"\b\w{3,}\b", title.lower()))
    title_intersection = query_words.intersection(title_words)
    
    score = len(intersection) + (len(title_intersection) * 2.0)
    return score


def retrieve_context(
    db: Session,
    query_text: str,
    *,
    category: str | None = None,
    limit: int = 3
) -> list[str]:
    """Retrieve top-K matching legal knowledge chunks from the database using RAG."""
    query_text_clean = query_text.strip()
    if not query_text_clean:
        return []

    stmt = select(LegalKnowledge)
    if category:
        stmt = stmt.where(LegalKnowledge.category == category)
    
    all_chunks = list(db.scalars(stmt))
    if not all_chunks:
        return []

    # Try embedding search first
    query_emb = get_query_embedding(query_text_clean)
    
    scored_chunks = []
    if query_emb:
        log_event(logger, logging.INFO, "rag_search_vector", query=query_text_clean[:60])
        for chunk in all_chunks:
            if chunk.embedding_json:
                sim = cosine_similarity(query_emb, chunk.embedding_json)
                scored_chunks.append((sim, chunk.content))
            else:
                # If chunk doesn't have an embedding yet, fall back to keyword score for this chunk
                kw_score = keyword_similarity(query_text_clean, chunk.title, chunk.content)
                # Normalize kw_score to a small similarity value
                sim = min(0.3, kw_score / 10.0)
                scored_chunks.append((sim, chunk.content))
    else:
        log_event(logger, logging.INFO, "rag_search_keyword_fallback", query=query_text_clean[:60])
        # Fall back to keyword search
        for chunk in all_chunks:
            kw_score = keyword_similarity(query_text_clean, chunk.title, chunk.content)
            scored_chunks.append((kw_score, chunk.content))

    # Sort descending by score and filter out zero scores
    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    results = [content for score, content in scored_chunks if score > 0.0]
    return results[:limit]


SEED_KNOWLEDGE_ARTICLES = [
    {
        "title": "Indian Rental and Lease Laws (Tenancy)",
        "category": "rental",
        "content": (
            "Under Indian tenancy laws (including Rent Control Acts of various States like Telangana, "
            "Maharashtra, Karnataka, and Delhi), a rental agreement is legally required to be registered if "
            "the lease term exceeds 11 months under Section 17 of the Registration Act, 1908. Tenant eviction "
            "cannot be done arbitrarily; the landlord must serve a formal eviction notice under the Transfer "
            "of Property Act, 1882, stating valid grounds such as non-payment of rent, subletting without consent, "
            "or bona fide personal requirement. Security deposits are typically refundable upon termination, subject "
            "to deductions for structural damages but excluding reasonable wear and tear."
        )
    },
    {
        "title": "Unpaid Salary and Labor Rights in India",
        "category": "employment",
        "content": (
            "Under the Payment of Wages Act, 1936 and the Industrial Disputes Act, 1947, an employer in India "
            "is legally obligated to pay wages / salary on time (generally before the 7th or 10th day of the "
            "following month depending on employee count). If an employer fails to pay salary, the employee can "
            "file a complaint with the Labour Commissioner or file a recovery suit under Section 33C of the "
            "Industrial Disputes Act. Employment agreements cannot enforce unreasonable restraint of trade; "
            "Section 27 of the Indian Contract Act, 1872 invalidates post-employment non-compete covenants, "
            "except for protection of trade secrets."
        )
    },
    {
        "title": "Maternity Benefits and Notice Period in India",
        "category": "employment",
        "content": (
            "The Maternity Benefit Act, 1961 (amended in 2017) mandates 26 weeks of fully paid maternity leave "
            "for female employees working in establishments with 10 or more employees. It is illegal to terminate "
            "a female employee during maternity leave. Notice periods for resignation or termination are governed "
            "by the employment agreement, typically ranging from 30 to 90 days. Unilateral termination by an "
            "employer without notice requires payment of salary in lieu of notice, except in cases of proven misconduct."
        )
    },
    {
        "title": "Trade Secrets and NDA Protection under Indian Law",
        "category": "nda",
        "content": (
            "India does not have a specific statutory legislation for trade secrets. Instead, trade secrets are "
            "protected through common law principles of equity and breach of confidence, and contractually through "
            "Non-Disclosure Agreements (NDAs). To be legally protected, the disclosing party must take reasonable "
            "steps to maintain confidentiality, and the receiving party must have explicitly agreed to the "
            "confidentiality. Remedies for breach of an NDA include temporary and permanent injunctions, specific "
            "performance, and damages under the Indian Contract Act, 1872."
        )
    },
    {
        "title": "Breach of Contract and Damages under Indian Contract Act",
        "category": "commercial",
        "content": (
            "The Indian Contract Act, 1872 (Sections 73 and 74) governs breach of contract. Section 73 provides that "
            "the party suffering from a breach is entitled to receive compensation for any loss or damage caused "
            "naturally in the usual course of things. Remote or indirect losses are not recoverable. Section 74 "
            "deals with liquidated damages (pre-estimated damages specified in the contract). The courts will award "
            "reasonable compensation not exceeding the specified amount, provided actual damage or loss is proved."
        )
    },
    {
        "title": "Consumer Rights and Filing Complaints in India",
        "category": "consumer",
        "content": (
            "The Consumer Protection Act, 2019 protects consumers against unfair trade practices, defective goods, "
            "and deficient services in India. Consumers can file complaints online via the E-Daakhil portal. "
            "The Act established a three-tier quasi-judicial system: District Commission (for claims up to INR 50 Lakhs), "
            "State Commission (claims up to INR 2 Crores), and National Commission (claims above INR 2 Crores). "
            "No court fee is charged for filing complaints up to INR 5 Lakhs, and consumers can represent themselves "
            "without hiring an advocate."
        )
    },
    {
        "title": "Indian Partnership Act, 1932 Rules and Dissolution",
        "category": "partnership",
        "content": (
            "Under the Indian Partnership Act, 1932, a partnership firm can be registered or unregistered. While "
            "registration is optional, unregistered firms cannot file suits against third parties. Partners have "
            "unlimited joint and several liability for all debts of the firm. A partnership can be dissolved by "
            "mutual consent, in accordance with contract terms, or by giving 14 days' written notice if the partnership "
            "is 'at will' under Section 43 of the Act. Profits and losses are shared equally unless otherwise agreed."
        )
    },
    {
        "title": "Vendor Contracts and Indemnification under Indian Law",
        "category": "vendor",
        "content": (
            "Vendor agreements in India govern the supply of goods and services. Key clauses include Limitation of "
            "Liability (restricting maximum damages to a percentage of fees paid), Indemnification (protecting against "
            "third-party IP claims, regulatory fines, or negligence), and Service Level Agreements (SLAs) specifying "
            "performance metrics and service credits. Force Majeure clauses excuse non-performance during unavoidable "
            "disruptions like natural disasters, acts of government, or epidemics."
        )
    }
]


def seed_legal_knowledge(db: Session) -> list[LegalKnowledge]:
    """Seed the database with high-quality legal knowledge chunks and compute embeddings if possible."""
    seeded: list[LegalKnowledge] = []
    
    # We check if there's any existing seeded knowledge to avoid duplicates
    existing_titles = set(db.scalars(select(LegalKnowledge.title)))
    
    for article in SEED_KNOWLEDGE_ARTICLES:
        if article["title"] in existing_titles:
            # Already seeded, retrieve it
            item = db.scalar(select(LegalKnowledge).where(LegalKnowledge.title == article["title"]))
            if item:
                # Update content just in case
                item.content = article["content"]
                item.category = article["category"]
                # Try to compute embedding if missing
                if not item.embedding_json:
                    item.embedding_json = get_query_embedding(article["content"])
                seeded.append(item)
            continue

        # Compute embedding
        emb = get_query_embedding(article["content"])
        
        item = LegalKnowledge(
            title=article["title"],
            category=article["category"],
            content=article["content"],
            jurisdiction="India",
            embedding_json=emb
        )
        db.add(item)
        db.flush()
        seeded.append(item)
        
    return seeded
