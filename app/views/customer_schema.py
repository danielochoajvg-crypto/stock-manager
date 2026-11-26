from pydantic import BaseModel, Field, field_validator
from typing import Optional

class CustomerBase(BaseModel):
    name:str = Field(...,min_length=1,max_length=150)
    email: str = Field(..., min_length=1, max_length=150)
    phone: Optional[str] = Field(None,max_length=50)

class CustomerCreate(CustomerBase):
    @field_validator("name", "email", mode="before")
    @classmethod
    def clean_required(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        parts = value.split("@")
        if len(parts) != 2 or not all(parts) or any(c.isspace() for c in value):
            raise ValueError("Ingrese un correo electrónico válido")
        return value.lower()

class CustomerResponse(CustomerBase):
    id: int
    
    class Config:
        from_attributes = True