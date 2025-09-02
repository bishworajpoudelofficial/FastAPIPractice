# schemas.py
from decimal import Decimal
from pydantic import BaseModel, Field, conint, constr, condecimal

class PackageBase(BaseModel):
    package_name: constr(strip_whitespace=True, min_length=1, max_length=100)
    package_duration: conint(ge=1) = Field(description="Duration in units (e.g., days, weeks, months)")
    duration_level: constr(strip_whitespace=True, min_length=1, max_length=50)
    fee: condecimal(max_digits=10, decimal_places=2) = Field(..., description="Total fee")

class PackageCreate(PackageBase):
    pass

class PackageUpdate(BaseModel):
    package_name: constr(strip_whitespace=True, min_length=1, max_length=100) | None = None
    package_duration: conint(ge=1) | None = None
    duration_level: constr(strip_whitespace=True, min_length=1, max_length=50) | None = None
    fee: condecimal(max_digits=10, decimal_places=2) | None = None

class PackageOut(PackageBase):
    id: int
    fee: Decimal

    class Config:
        from_attributes = True
