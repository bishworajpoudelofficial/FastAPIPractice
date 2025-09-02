# main.py
import os
from fastapi import FastAPI, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from typing import List, Optional

from database import engine, Base, get_session
from models import Package
from schemas import PackageCreate, PackageUpdate, PackageOut

app = FastAPI(title="Packages API", version="1.0.0")

# (Optional) Auto-create tables on startup (safe for dev; use migrations in prod)
@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        # This will NOT drop existing tables; it just ensures the table exists.
        await conn.run_sync(Base.metadata.create_all)

# Health check
@app.get("/health", tags=["system"])
async def health():
    return {"status": "ok"}

# Create
@app.post("/packages", response_model=PackageOut, status_code=status.HTTP_201_CREATED, tags=["packages"])
async def create_package(payload: PackageCreate, session: AsyncSession = Depends(get_session)):
    new_pkg = Package(
        package_name=payload.package_name,
        package_duration=payload.package_duration,
        duration_level=payload.duration_level,
        fee=payload.fee
    )
    session.add(new_pkg)
    await session.commit()
    await session.refresh(new_pkg)
    return new_pkg

# Read (list) with simple pagination & optional search by name
@app.get("/packages", response_model=List[PackageOut], tags=["packages"])
async def list_packages(
    q: Optional[str] = Query(None, description="Search by package_name (icontains)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    session: AsyncSession = Depends(get_session)
):
    stmt = select(Package)
    if q:
        # Use ILIKE for case-insensitive partial match
        stmt = stmt.where(Package.package_name.ilike(f"%{q}%"))
    stmt = stmt.offset(skip).limit(limit)
    result = await session.execute(stmt)
    return result.scalars().all()

# Read (single)
@app.get("/packages/{package_id}", response_model=PackageOut, tags=["packages"])
async def get_package(package_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Package).where(Package.id == package_id))
    pkg = result.scalar_one_or_none()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")
    return pkg

# Update (full/partial)
@app.patch("/packages/{package_id}", response_model=PackageOut, tags=["packages"])
async def update_package(package_id: int, payload: PackageUpdate, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Package).where(Package.id == package_id))
    pkg = result.scalar_one_or_none()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")

    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(pkg, field, value)

    await session.commit()
    await session.refresh(pkg)
    return pkg

# Delete
@app.delete("/packages/{package_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["packages"])
async def delete_package(package_id: int, session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Package).where(Package.id == package_id))
    pkg = result.scalar_one_or_none()
    if not pkg:
        raise HTTPException(status_code=404, detail="Package not found")

    await session.delete(pkg)
    await session.commit()
    return None
