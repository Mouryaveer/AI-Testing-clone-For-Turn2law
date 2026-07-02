from fastapi import APIRouter

from app.api.v1.routes import admin, auth, cases, chat, consultations, documents, lawyers, messages, navigator, public

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(cases.router, prefix="/cases", tags=["cases"])
api_router.include_router(consultations.router, prefix="/consultations", tags=["consultations"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(navigator.router, prefix="/navigator", tags=["navigator"])
api_router.include_router(documents.router, tags=["documents"])
api_router.include_router(messages.router, prefix="/messages", tags=["messages"])
api_router.include_router(public.router, tags=["public"])
api_router.include_router(lawyers.router, prefix="/lawyers", tags=["lawyers"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
