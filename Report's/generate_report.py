from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib import colors
from datetime import datetime

# Create PDF
pdf_path = "Turn2Law_Technical_Report.pdf"
doc = SimpleDocTemplate(pdf_path, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
story = []
styles = getSampleStyleSheet()

# Custom styles
title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor('#1a1a1a'), spaceAfter=30, alignment=TA_CENTER, fontName='Helvetica-Bold')
heading1_style = ParagraphStyle('CustomHeading1', parent=styles['Heading1'], fontSize=16, textColor=colors.HexColor('#2c3e50'), spaceAfter=12, spaceBefore=12, fontName='Helvetica-Bold')
heading2_style = ParagraphStyle('CustomHeading2', parent=styles['Heading2'], fontSize=14, textColor=colors.HexColor('#34495e'), spaceAfter=10, spaceBefore=10, fontName='Helvetica-Bold')
heading3_style = ParagraphStyle('CustomHeading3', parent=styles['Heading3'], fontSize=12, textColor=colors.HexColor('#7f8c8d'), spaceAfter=8, spaceBefore=8, fontName='Helvetica-Bold')
body_style = ParagraphStyle('CustomBody', parent=styles['BodyText'], fontSize=10, alignment=TA_JUSTIFY, spaceAfter=8, leading=14)
bullet_style = ParagraphStyle('CustomBullet', parent=styles['BodyText'], fontSize=10, leftIndent=20, spaceAfter=6, leading=14)

# Title Page
story.append(Spacer(1, 1.5*inch))
story.append(Paragraph("Turn2Law", title_style))
story.append(Paragraph("AI-Powered Legal Document Automation System", ParagraphStyle('Subtitle', parent=styles['Heading2'], fontSize=14, textColor=colors.HexColor('#7f8c8d'), alignment=TA_CENTER, spaceAfter=20)))
story.append(Spacer(1, 0.3*inch))
story.append(Paragraph("Technical Architecture & System Design Report", ParagraphStyle('Subtitle2', parent=styles['Heading3'], fontSize=12, textColor=colors.HexColor('#95a5a6'), alignment=TA_CENTER, spaceAfter=40)))
story.append(Spacer(1, 1*inch))
story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", ParagraphStyle('Date', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#95a5a6'), alignment=TA_CENTER)))
story.append(PageBreak())

# 1. Executive Summary
story.append(Paragraph("1. Executive Summary", heading1_style))
story.append(Paragraph("Turn2Law is an AI-powered legal document automation platform designed specifically for the Indian legal ecosystem. The system leverages LangGraph-based intelligent agents integrated with a FastAPI backend to generate professional legal documents in PDF format through conversational interactions.", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("<b>Problem Solved:</b> Traditional legal document drafting is time-consuming, expensive, and requires specialized legal expertise. Turn2Law democratizes access to legal documentation by automating the generation of common legal documents (NDAs, Rent Agreements, MOUs, etc.) through an AI-powered conversational interface.", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("<b>Key Innovation:</b> The system combines LangChain tool integration with LangGraph workflow orchestration to create an intelligent agent that can detect user intent, extract structured data from natural language, select appropriate legal clauses, and generate professionally formatted PDF documents—all through a simple chat interface.", body_style))
story.append(Spacer(1, 0.2*inch))

# 2. Problem Statement
story.append(Paragraph("2. Problem Statement", heading1_style))
story.append(Paragraph("Challenges in Traditional Legal Document Drafting:", heading2_style))
story.append(Paragraph("• <b>High Cost:</b> Legal consultation and document drafting services are prohibitively expensive for individuals and small businesses", bullet_style))
story.append(Paragraph("• <b>Time-Intensive:</b> Manual drafting requires multiple iterations and back-and-forth communication", bullet_style))
story.append(Paragraph("• <b>Expertise Barrier:</b> Users lack legal knowledge to draft compliant documents independently", bullet_style))
story.append(Paragraph("• <b>Static Templates:</b> Existing template-based solutions lack flexibility and contextual adaptation", bullet_style))
story.append(Paragraph("• <b>Manual Processes:</b> No intelligent extraction of requirements from user conversations", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("<b>Need for Automation:</b> The legal-tech industry requires AI-driven workflows that can understand user intent, extract structured information from unstructured conversations, and generate jurisdiction-aware legal documents automatically.", body_style))
story.append(Spacer(1, 0.2*inch))

# 3. Solution Overview
story.append(Paragraph("3. Solution Overview", heading1_style))
story.append(Paragraph("Turn2Law provides an end-to-end automated legal document generation system powered by AI agents. Users interact with LawGPT (the conversational AI assistant) through a chat interface, describe their requirements in natural language, and receive professionally formatted PDF documents.", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Key Features:", heading2_style))
story.append(Paragraph("• <b>Chat-Based Interaction (LawGPT):</b> Natural language interface for document requests", bullet_style))
story.append(Paragraph("• <b>Intelligent Intent Detection:</b> Automatically identifies whether user wants legal guidance or document generation", bullet_style))
story.append(Paragraph("• <b>Data Extraction:</b> Extracts structured fields (parties, dates, terms) from conversational text", bullet_style))
story.append(Paragraph("• <b>Clause Selection:</b> Jurisdiction-aware legal clause injection (e.g., Indian Contract Act, 1872)", bullet_style))
story.append(Paragraph("• <b>Template Rendering:</b> Jinja2-based dynamic document generation", bullet_style))
story.append(Paragraph("• <b>PDF Generation:</b> ReportLab-powered professional PDF output with download links", bullet_style))
story.append(Paragraph("• <b>Database Persistence:</b> All conversations, drafts, and documents stored in PostgreSQL", bullet_style))
story.append(PageBreak())

# 4. System Architecture
story.append(Paragraph("4. System Architecture", heading1_style))
story.append(Paragraph("Backend Layer (FastAPI):", heading2_style))
story.append(Paragraph("The FastAPI backend serves as the orchestration layer, exposing RESTful endpoints for chat interactions and document management. The primary endpoint <b>/api/v1/threads/{thread_id}/messages</b> handles incoming user messages and triggers the agent workflow.", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Database Layer (SQLAlchemy + PostgreSQL):", heading2_style))
story.append(Paragraph("Key Models:", heading3_style))
story.append(Paragraph("• <b>ChatThread:</b> Represents conversation sessions with user_id, title, jurisdiction, and archived status", bullet_style))
story.append(Paragraph("• <b>ChatMessage:</b> Stores individual messages with role (user/assistant/system/tool), content, and citations", bullet_style))
story.append(Paragraph("• <b>DocumentTemplate:</b> Defines document schemas, Jinja2 templates, categories, and versioning", bullet_style))
story.append(Paragraph("• <b>DocumentDraft:</b> Persists generated documents with input_json, rendered_html, and status tracking", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Agent Layer (LangChain + LangGraph):", heading2_style))
story.append(Paragraph("<b>LangChain:</b> Provides tool integration framework for LLM interactions and prompt management", body_style))
story.append(Paragraph("<b>LangGraph:</b> Orchestrates the multi-node workflow as a state machine with conditional routing", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("PDF Generation Layer (ReportLab):", heading2_style))
story.append(Paragraph("Converts rendered HTML templates into professional PDF documents with proper formatting, headers, and legal clause structure.", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Optional RAG Layer (Future Scope):", heading2_style))
story.append(Paragraph("Designed for vector-based legal clause retrieval from a knowledge base of precedents and jurisdiction-specific regulations.", body_style))
story.append(Spacer(1, 0.2*inch))

# 5. Technology Stack
story.append(Paragraph("5. Technology Stack", heading1_style))
tech_data = [
    ['Component', 'Technology', 'Rationale'],
    ['Backend Framework', 'FastAPI (Python)', 'High-performance async API with automatic OpenAPI docs'],
    ['Agent Framework', 'LangChain + LangGraph', 'Modular tool integration and workflow orchestration'],
    ['Database', 'PostgreSQL + SQLAlchemy 2.0', 'Production-grade relational DB with ORM'],
    ['PDF Generation', 'ReportLab', 'Industry-standard Python PDF library'],
    ['Template Engine', 'Jinja2', 'Flexible HTML/text templating'],
    ['Storage', 'Local Filesystem', 'Simple MVP storage (S3-ready architecture)'],
    ['AI Models', 'Google Gemini / OpenAI', 'Configurable LLM providers with fallback'],
    ['Migration Tool', 'Alembic', 'Database schema version control'],
]
tech_table = Table(tech_data, colWidths=[1.5*inch, 2*inch, 3*inch])
tech_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 10),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ('FONTSIZE', (0, 1), (-1, -1), 9),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
]))
story.append(tech_table)
story.append(PageBreak())

# 6. Detailed Workflow
story.append(Paragraph("6. Detailed Workflow (Step-by-Step)", heading1_style))
story.append(Paragraph("Complete Document Generation Flow:", heading2_style))
story.append(Paragraph("<b>Step 1: User Input</b> → User sends message via POST /api/v1/threads/{thread_id}/messages", bullet_style))
story.append(Paragraph("<b>Step 2: API Endpoint</b> → FastAPI route (chat.py) receives request and validates payload", bullet_style))
story.append(Paragraph("<b>Step 3: ChatMessage Stored</b> → User message persisted to database with role='user'", bullet_style))
story.append(Paragraph("<b>Step 4: Agent Triggered</b> → chat_flow_service.py invokes execute_legal_agent()", bullet_style))
story.append(Paragraph("<b>Step 5: Intent Detection</b> → intent.py node analyzes message for document generation keywords", bullet_style))
story.append(Paragraph("<b>Step 6: Template Resolution</b> → Matches document type (NDA, MOU, etc.) to template catalog", bullet_style))
story.append(Paragraph("<b>Step 7: Data Extraction</b> → extraction.py uses regex patterns to extract parties, dates, terms", bullet_style))
story.append(Paragraph("<b>Step 8: Missing Info Loop</b> → If required fields missing, prompts user for additional details", bullet_style))
story.append(Paragraph("<b>Step 9: Clause Selection</b> → clause.py injects jurisdiction-specific legal clauses", bullet_style))
story.append(Paragraph("<b>Step 10: Template Rendering</b> → template.py fills Jinja2 template with extracted data", bullet_style))
story.append(Paragraph("<b>Step 11: PDF Generation</b> → pdf_tool.py converts HTML to PDF using ReportLab", bullet_style))
story.append(Paragraph("<b>Step 12: Storage</b> → PDF saved to filesystem, download URL generated", bullet_style))
story.append(Paragraph("<b>Step 13: DocumentDraft Stored</b> → Draft record created with template_id, input_json, rendered_html", bullet_style))
story.append(Paragraph("<b>Step 14: Response Returned</b> → Assistant message with download link sent to user", bullet_style))
story.append(Spacer(1, 0.2*inch))

# 7. Agent Design
story.append(Paragraph("7. Agent Design (Core Architecture)", heading1_style))
story.append(Paragraph("What is an AI Agent in This System?", heading2_style))
story.append(Paragraph("An AI agent is an autonomous workflow that perceives user input, makes decisions through a state machine, invokes tools, and produces structured outputs. Unlike a simple chatbot that only generates text responses, Turn2Law's agent executes a multi-step pipeline with conditional logic.", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Chatbot vs Agent:", heading2_style))
story.append(Paragraph("• <b>Chatbot:</b> Single LLM call → text response", bullet_style))
story.append(Paragraph("• <b>Agent:</b> Multi-node workflow → intent detection → data extraction → tool execution → structured output", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("LangGraph Node Structure:", heading2_style))
story.append(Paragraph("• <b>intent node:</b> Detects user intent (legal_guidance vs document_generation)", bullet_style))
story.append(Paragraph("• <b>resolve_template node:</b> Maps document type to template definition", bullet_style))
story.append(Paragraph("• <b>extraction node:</b> Extracts structured fields using regex and NLP patterns", bullet_style))
story.append(Paragraph("• <b>missing_info node:</b> Handles incomplete data by prompting user", bullet_style))
story.append(Paragraph("• <b>clause node:</b> Selects jurisdiction-aware legal clauses", bullet_style))
story.append(Paragraph("• <b>template node:</b> Renders Jinja2 template with extracted data", bullet_style))
story.append(Paragraph("• <b>generate_pdf node:</b> Converts HTML to PDF using ReportLab", bullet_style))
story.append(Paragraph("• <b>general node:</b> Provides legal guidance for non-document queries", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Tool Calling Mechanism:", heading2_style))
story.append(Paragraph("The agent uses LangGraph's conditional routing to decide which node to execute next based on the current state. For example, if intent='document_generation', the graph routes to resolve_template; if missing_fields exist, it routes to missing_info node.", body_style))
story.append(PageBreak())

# 8. File/Module Structure
story.append(Paragraph("8. File/Module Structure", heading1_style))
story.append(Paragraph("Project Organization:", heading2_style))
story.append(Paragraph("<b>routers/</b> (app/api/v1/routes/):", heading3_style))
story.append(Paragraph("• chat.py: Thread and message endpoints", bullet_style))
story.append(Paragraph("• documents.py: Document management endpoints", bullet_style))
story.append(Paragraph("• auth.py, cases.py, lawyers.py: Additional feature routes", bullet_style))
story.append(Spacer(1, 0.05*inch))
story.append(Paragraph("<b>agents/</b> (app/agents/):", heading3_style))
story.append(Paragraph("• legal_agent.py: LangGraph workflow definition and compilation", bullet_style))
story.append(Paragraph("• state.py: AgentState TypedDict schema", bullet_style))
story.append(Paragraph("• rules.py: Deterministic intent detection and data extraction logic", bullet_style))
story.append(Paragraph("• nodes/: Individual workflow nodes (intent, extraction, clause, pdf_tool, template)", bullet_style))
story.append(Spacer(1, 0.05*inch))
story.append(Paragraph("<b>services/</b> (app/services/):", heading3_style))
story.append(Paragraph("• agent_service.py: Executes legal agent and handles PDF persistence", bullet_style))
story.append(Paragraph("• chat_flow_service.py: Orchestrates message processing and database transactions", bullet_style))
story.append(Paragraph("• chat_service.py: CRUD operations for threads and messages", bullet_style))
story.append(Paragraph("• document_service.py: Document draft creation and management", bullet_style))
story.append(Paragraph("• template_service.py: Template resolution from database", bullet_style))
story.append(Paragraph("• storage_service.py: File persistence and URL generation", bullet_style))
story.append(Spacer(1, 0.05*inch))
story.append(Paragraph("<b>models/</b> (app/models/):", heading3_style))
story.append(Paragraph("• core.py: SQLAlchemy ORM models for all database tables", bullet_style))
story.append(Spacer(1, 0.05*inch))
story.append(Paragraph("<b>utils/</b> (app/utils/):", heading3_style))
story.append(Paragraph("• template_catalog.py: In-memory template definitions with schemas", bullet_style))
story.append(Paragraph("• errors.py: Custom exception classes", bullet_style))
story.append(Paragraph("• responses.py: Standardized API response formatters", bullet_style))
story.append(Spacer(1, 0.2*inch))

# 9. Database Design
story.append(Paragraph("9. Database Design Explanation", heading1_style))
story.append(Paragraph("Data Flow Through Database Models:", heading2_style))
story.append(Paragraph("<b>ChatThread:</b> Represents a conversation session. Each thread has a user_id, title (auto-generated from first message), jurisdiction (default: India), and archived flag. Threads provide conversation context and grouping.", body_style))
story.append(Spacer(1, 0.05*inch))
story.append(Paragraph("<b>ChatMessage:</b> Stores individual messages within a thread. Each message has a role (user/assistant/system/tool), content (text), citations_json (for future RAG), and moderation_json. Messages are ordered by created_at timestamp.", body_style))
story.append(Spacer(1, 0.05*inch))
story.append(Paragraph("<b>DocumentTemplate:</b> Defines reusable document templates with slug (unique identifier), name, category, schema_json (required fields), template_version, and is_active flag. Templates are resolved at runtime from template_catalog.py.", body_style))
story.append(Spacer(1, 0.05*inch))
story.append(Paragraph("<b>DocumentDraft:</b> Stores generated documents with user_id, template_id (foreign key), title, input_json (extracted data + artifact metadata), rendered_html (final document), and status (draft/generated). This enables document versioning and regeneration.", body_style))
story.append(Spacer(1, 0.2*inch))

# 10. Error Handling
story.append(Paragraph("10. Error Handling & Stability", heading1_style))
story.append(Paragraph("Try/Catch Handling:", heading2_style))
story.append(Paragraph("• All agent nodes wrapped in try-except blocks to prevent workflow crashes", bullet_style))
story.append(Paragraph("• Database operations use SQLAlchemy session management with rollback on failure", bullet_style))
story.append(Paragraph("• LLM calls have fallback to rule-based responses when API unavailable", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("API Error Responses:", heading2_style))
story.append(Paragraph("• Custom AppError exception class with status_code and message", bullet_style))
story.append(Paragraph("• Global exception handlers return standardized JSON error responses", bullet_style))
story.append(Paragraph("• HTTP 500 errors logged with request context for debugging", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Fail-Safe Mechanisms:", heading2_style))
story.append(Paragraph("• If PDF generation fails, user still receives assistant message with error explanation", bullet_style))
story.append(Paragraph("• If template resolution fails, agent provides list of supported document types", bullet_style))
story.append(Paragraph("• Database transaction isolation ensures partial failures don't corrupt data", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Logging:", heading2_style))
story.append(Paragraph("• Structured logging with log_event() function for all critical operations", bullet_style))
story.append(Paragraph("• Request/response logging middleware tracks API performance", bullet_style))
story.append(Paragraph("• Agent execution logs include thread_id, action, and error details", bullet_style))
story.append(PageBreak())

# 11. Security & Legal
story.append(Paragraph("11. Security & Legal Considerations", heading1_style))
story.append(Paragraph("Data Privacy:", heading2_style))
story.append(Paragraph("• User conversations and generated documents stored in PostgreSQL with user_id isolation", bullet_style))
story.append(Paragraph("• No PII shared with external LLM providers (data extraction uses local rules)", bullet_style))
story.append(Paragraph("• File storage uses UUID-based filenames to prevent enumeration attacks", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Legal Disclaimers:", heading2_style))
story.append(Paragraph("• System generates draft documents, not legally binding final versions", bullet_style))
story.append(Paragraph("• Users advised to consult licensed advocates for formal legal advice", bullet_style))
story.append(Paragraph("• Jurisdiction-specific clauses are templates, not legal opinions", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Risks of Automated Legal Drafting:", heading2_style))
story.append(Paragraph("• AI-generated clauses may not cover all edge cases or recent legal precedents", bullet_style))
story.append(Paragraph("• Extraction errors could lead to incorrect party names or terms", bullet_style))
story.append(Paragraph("• Jurisdiction detection relies on user input accuracy", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Importance of Human Validation:", heading2_style))
story.append(Paragraph("• All generated documents should be reviewed by legal professionals before execution", bullet_style))
story.append(Paragraph("• System designed as a drafting assistant, not a replacement for lawyers", bullet_style))
story.append(Spacer(1, 0.2*inch))

# 12. Performance & Scalability
story.append(Paragraph("12. Performance & Scalability", heading1_style))
story.append(Paragraph("Async Processing:", heading2_style))
story.append(Paragraph("• FastAPI async endpoints enable concurrent request handling", bullet_style))
story.append(Paragraph("• Database queries use SQLAlchemy async session support (future enhancement)", bullet_style))
story.append(Paragraph("• Agent execution runs synchronously but can be moved to background workers", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Database Optimization:", heading2_style))
story.append(Paragraph("• Indexed columns: user_id, thread_id, template slug, created_at timestamps", bullet_style))
story.append(Paragraph("• Foreign key constraints ensure referential integrity", bullet_style))
story.append(Paragraph("• JSON columns for flexible metadata storage without schema migrations", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Caching Templates:", heading2_style))
story.append(Paragraph("• Template definitions cached in-memory using @lru_cache decorator", bullet_style))
story.append(Paragraph("• Reduces database queries for frequently used templates", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Future Scaling (Cloud Deployment):", heading2_style))
story.append(Paragraph("• Horizontal scaling: Deploy multiple FastAPI instances behind load balancer", bullet_style))
story.append(Paragraph("• Storage: Migrate from local filesystem to AWS S3 or MinIO", bullet_style))
story.append(Paragraph("• Caching: Add Redis for session management and template caching", bullet_style))
story.append(Paragraph("• Queue: Use Celery + Redis for async agent execution", bullet_style))
story.append(Paragraph("• Database: PostgreSQL read replicas for query scaling", bullet_style))
story.append(Spacer(1, 0.2*inch))

# 13. Future Enhancements
story.append(Paragraph("13. Future Enhancements", heading1_style))
story.append(Paragraph("RAG Integration (Legal Clause Retrieval):", heading2_style))
story.append(Paragraph("• Vector database (Pinecone/Weaviate) for legal precedent search", bullet_style))
story.append(Paragraph("• Embedding-based clause retrieval from Indian legal corpus", bullet_style))
story.append(Paragraph("• Citation generation with case law references", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Multi-Document Support:", heading2_style))
story.append(Paragraph("• Generate multiple related documents (e.g., NDA + Service Agreement)", bullet_style))
story.append(Paragraph("• Document bundling and ZIP download", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Jurisdiction-Aware Drafting:", heading2_style))
story.append(Paragraph("• State-specific legal requirements (e.g., Maharashtra Rent Control Act)", bullet_style))
story.append(Paragraph("• Multi-language support (Hindi, Tamil, Bengali)", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Lawyer Marketplace Integration:", heading2_style))
story.append(Paragraph("• Connect users with verified lawyers for document review", bullet_style))
story.append(Paragraph("• Lawyer dashboard for draft review and approval workflow", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Digital Signatures:", heading2_style))
story.append(Paragraph("• Integration with Aadhaar eSign or DocuSign", bullet_style))
story.append(Paragraph("• Blockchain-based document verification", bullet_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Advanced Features:", heading2_style))
story.append(Paragraph("• Voice input for document generation", bullet_style))
story.append(Paragraph("• Document comparison and version control", bullet_style))
story.append(Paragraph("• Automated compliance checking against regulations", bullet_style))
story.append(PageBreak())

# 14. Conclusion
story.append(Paragraph("14. Conclusion", heading1_style))
story.append(Paragraph("Summary of System Capabilities:", heading2_style))
story.append(Paragraph("Turn2Law successfully demonstrates an end-to-end AI-powered legal document automation system that combines conversational AI, intelligent workflow orchestration, and professional document generation. The system handles intent detection, data extraction, clause selection, template rendering, and PDF generation through a unified agent architecture.", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Impact on Legal-Tech Industry:", heading2_style))
story.append(Paragraph("This system addresses a critical gap in the Indian legal-tech market by providing affordable, accessible, and intelligent document automation. By reducing the time and cost of legal drafting from hours to minutes, Turn2Law empowers individuals, startups, and small businesses to access legal services that were previously out of reach.", body_style))
story.append(Spacer(1, 0.1*inch))
story.append(Paragraph("Why This is a Strong MVP/Startup Foundation:", heading2_style))
story.append(Paragraph("• <b>Production-Ready Architecture:</b> FastAPI + PostgreSQL + LangGraph provides a scalable foundation", bullet_style))
story.append(Paragraph("• <b>Modular Design:</b> Easy to add new document types, jurisdictions, and features", bullet_style))
story.append(Paragraph("• <b>AI-First Approach:</b> Agent-based architecture enables continuous improvement through feedback loops", bullet_style))
story.append(Paragraph("• <b>Market Validation:</b> Solves real pain points in legal document access and affordability", bullet_style))
story.append(Paragraph("• <b>Monetization Potential:</b> Freemium model (basic docs free, premium templates paid), lawyer marketplace commissions, API licensing", bullet_style))
story.append(Paragraph("• <b>Competitive Advantage:</b> Conversational interface + jurisdiction-aware automation + professional PDF output", bullet_style))
story.append(Spacer(1, 0.2*inch))
story.append(Paragraph("Turn2Law represents a significant advancement in legal-tech automation, combining cutting-edge AI technologies with practical legal workflows to create a system that is both technically sophisticated and user-friendly. The architecture is designed for rapid iteration, feature expansion, and scale—making it an ideal foundation for a legal-tech startup targeting the Indian market.", body_style))
story.append(Spacer(1, 0.3*inch))
story.append(Paragraph("— End of Report —", ParagraphStyle('End', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#95a5a6'), alignment=TA_CENTER)))

# Build PDF
doc.build(story)
print(f"Report generated: {pdf_path}")
