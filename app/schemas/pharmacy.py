from datetime import datetime
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=4, max_length=128)
    admin_password: str | None = None


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class UserOut(BaseModel):
    id: int
    username: str
    role: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class RegisterResponse(BaseModel):
    status: str = "registered"
    user: UserOut


class ClientCreate(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=150)
    phone_or_note: str | None = Field(default=None, max_length=255)


class ClientOut(BaseModel):
    id: int
    full_name: str
    phone_or_note: str | None = None


class RecommendationCreate(BaseModel):
    client_id: int = Field(..., ge=1)
    categories: list[str] = Field(..., min_length=1)
    evidence: str | None = None


class MedicineOut(BaseModel):
    id: int
    name: str
    category: str
    description: str
    evidence_type: str
    tag: str


class RecommendationResponse(BaseModel):
    recommendation_id: int
    client_id: int
    categories: list[str]
    count: int
    medicines: list[MedicineOut]


class HistoryItemOut(BaseModel):
    client_id: int
    client_name: str
    recommendation_id: int
    recommendation_date: datetime | str
    medicine_number: int
    medicine_name: str
    medicine_category: str
    evidence_type: str
    tag: str


class SupplierOut(BaseModel):
    id: int
    name: str
    supplier_type: str
    address: str
    notes: str | None = None
