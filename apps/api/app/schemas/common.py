from typing import Generic, TypeVar

from pydantic import BaseModel
from pydantic.generics import GenericModel

T = TypeVar("T")


class MetaEnvelope(BaseModel):
    request_id: str | None = None


class ApiResponse(GenericModel, Generic[T]):
    success: bool = True
    data: T
    meta: MetaEnvelope = MetaEnvelope()
