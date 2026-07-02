from pydantic import BaseModel, EmailStr


class ContactLeadCreate(BaseModel):
    first_name: str
    last_name: str | None = None
    email: EmailStr
    phone: str | None = None
    message: str
    source_page: str | None = None
