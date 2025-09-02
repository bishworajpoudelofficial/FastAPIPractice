# models.py
from decimal import Decimal
from sqlalchemy import Integer, String, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class Package(Base):
    __tablename__ = "packages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    package_name: Mapped[str] = mapped_column(String(100), nullable=False)
    package_duration: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_level: Mapped[str] = mapped_column(String(50), nullable=False)
    fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)  # ✅ use Decimal
