"""
SQLAlchemy ORM models for database tables.

This module contains SQLAlchemy ORM models that map to the database schema.
These models can be used with the async session from the connection module.
"""

from datetime import datetime, date, time
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import (
    Column, Integer, String, Text, Boolean, Date, Time, DateTime,
    Numeric, ForeignKey, Index, func
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import select, delete, update

from app.db.connection import Base


class Store(Base):
    """Store model representing physical and virtual stores."""

    __tablename__ = "stores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    store_code: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[Optional[str]] = mapped_column(Text)
    city: Mapped[Optional[str]] = mapped_column(String(50))
    state: Mapped[Optional[str]] = mapped_column(String(20))
    country: Mapped[str] = mapped_column(String(50), default="Brazil")
    postal_code: Mapped[Optional[str]] = mapped_column(String(10))
    manager_name: Mapped[Optional[str]] = mapped_column(String(100))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    email: Mapped[Optional[str]] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    sales: Mapped[List["Sale"]] = relationship("Sale", back_populates="store")

    def __repr__(self) -> str:
        return f"<Store(id={self.id}, code='{self.store_code}', name='{self.name}')>"


class SalesChannel(Base):
    """Sales channel model for different sales channels."""

    __tablename__ = "sales_channels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    channel_code: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    commission_rate: Mapped[Decimal] = mapped_column(
        Numeric(5, 4), default=0.0000)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    sales: Mapped[List["Sale"]] = relationship(
        "Sale", back_populates="channel")

    def __repr__(self) -> str:
        return f"<SalesChannel(id={self.id}, code='{self.channel_code}', name='{self.name}')>"


class Product(Base):
    """Product model for product catalog."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    category: Mapped[Optional[str]] = mapped_column(String(50))
    brand: Mapped[Optional[str]] = mapped_column(String(50))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    cost_price: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    barcode: Mapped[Optional[str]] = mapped_column(String(50))
    weight: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 3))
    dimensions: Mapped[Optional[str]] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    sale_items: Mapped[List["SaleItem"]] = relationship(
        "SaleItem", back_populates="product")

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, code='{self.product_code}', name='{self.name}')>"


class Customer(Base):
    """Customer model for customer information."""

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_code: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(100))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    date_of_birth: Mapped[Optional[date]] = mapped_column(Date)
    gender: Mapped[Optional[str]] = mapped_column(String(10))
    address: Mapped[Optional[str]] = mapped_column(Text)
    city: Mapped[Optional[str]] = mapped_column(String(50))
    state: Mapped[Optional[str]] = mapped_column(String(20))
    postal_code: Mapped[Optional[str]] = mapped_column(String(10))
    registration_date: Mapped[date] = mapped_column(
        Date, default=func.current_date())
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    sales: Mapped[List["Sale"]] = relationship(
        "Sale", back_populates="customer")

    def __repr__(self) -> str:
        return f"<Customer(id={self.id}, code='{self.customer_code}', name='{self.first_name} {self.last_name}')>"


class Sale(Base):
    """Sale model for main sales transactions."""

    __tablename__ = "sales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sale_code: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False)
    store_id: Mapped[int] = mapped_column(Integer, ForeignKey("stores.id"))
    channel_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sales_channels.id"))
    customer_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("customers.id"))
    sale_date: Mapped[date] = mapped_column(Date, nullable=False)
    sale_time: Mapped[Optional[time]] = mapped_column(
        Time, default=func.current_time())
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0.00)
    tax_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0.00)
    net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    payment_method: Mapped[Optional[str]] = mapped_column(String(20))
    payment_status: Mapped[str] = mapped_column(
        String(20), default="completed")
    notes: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    store: Mapped["Store"] = relationship("Store", back_populates="sales")
    channel: Mapped["SalesChannel"] = relationship(
        "SalesChannel", back_populates="sales")
    customer: Mapped["Customer"] = relationship(
        "Customer", back_populates="sales")
    items: Mapped[List["SaleItem"]] = relationship(
        "SaleItem", back_populates="sale", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Sale(id={self.id}, code='{self.sale_code}', amount={self.net_amount})>"


class SaleItem(Base):
    """Sale item model for individual items sold in each transaction."""

    __tablename__ = "sale_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sale_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sales.id", ondelete="CASCADE"))
    product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id"))
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0.00)
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    # Relationships
    sale: Mapped["Sale"] = relationship("Sale", back_populates="items")
    product: Mapped["Product"] = relationship(
        "Product", back_populates="sale_items")

    def __repr__(self) -> str:
        return f"<SaleItem(id={self.id}, sale_id={self.sale_id}, product_id={self.product_id}, qty={self.quantity})>"


class SalesSummary(Base):
    """Sales performance summary table for analytics."""

    __tablename__ = "sales_summary"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    summary_date: Mapped[date] = mapped_column(Date, nullable=False)
    store_id: Mapped[int] = mapped_column(Integer, ForeignKey("stores.id"))
    channel_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sales_channels.id"))
    total_sales: Mapped[Decimal] = mapped_column(Numeric(15, 2), default=0.00)
    total_transactions: Mapped[int] = mapped_column(Integer, default=0)
    avg_ticket_size: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=0.00)
    top_product_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("products.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())

    def __repr__(self) -> str:
        return f"<SalesSummary(id={self.id}, date={self.summary_date}, sales={self.total_sales})>"


# Create indexes
Index('idx_sales_date', Sale.sale_date)
Index('idx_sales_store', Sale.store_id)
Index('idx_sales_channel', Sale.channel_id)
Index('idx_sales_customer', Sale.customer_id)
Index('idx_sale_items_sale', SaleItem.sale_id)
Index('idx_sale_items_product', SaleItem.product_id)
Index('idx_stores_code', Store.store_code)
Index('idx_products_code', Product.product_code)
Index('idx_customers_code', Customer.customer_code)
Index('idx_sales_summary_date', SalesSummary.summary_date)


# Repository pattern example classes
class StoreRepository:
    """Repository for Store operations using SQLAlchemy."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Store]:
        """Get all stores with pagination."""
        result = await self.session.execute(
            select(Store)
            .offset(skip)
            .limit(limit)
            .order_by(Store.created_at.desc())
        )
        return result.scalars().all()

    async def get_by_id(self, store_id: int) -> Optional[Store]:
        """Get store by ID."""
        result = await self.session.execute(
            select(Store).where(Store.id == store_id)
        )
        return result.scalar_one_or_none()

    async def get_by_code(self, store_code: str) -> Optional[Store]:
        """Get store by code."""
        result = await self.session.execute(
            select(Store).where(Store.store_code == store_code)
        )
        return result.scalar_one_or_none()

    async def create(self, store_data: dict) -> Store:
        """Create a new store."""
        store = Store(**store_data)
        self.session.add(store)
        await self.session.flush()  # To get the ID
        return store

    async def update(self, store_id: int, store_data: dict) -> Optional[Store]:
        """Update an existing store."""
        result = await self.session.execute(
            update(Store)
            .where(Store.id == store_id)
            .values(**store_data)
            .returning(Store)
        )
        return result.scalar_one_or_none()

    async def delete(self, store_id: int) -> bool:
        """Delete a store."""
        result = await self.session.execute(
            delete(Store).where(Store.id == store_id)
        )
        return result.rowcount > 0

    async def count(self) -> int:
        """Count total stores."""
        result = await self.session.execute(
            select(func.count(Store.id))
        )
        return result.scalar()


# Usage example functions
async def example_usage(session: AsyncSession):
    """Example of how to use SQLAlchemy models with async session."""

    # Using raw queries with text()
    from sqlalchemy import text
    result = await session.execute(text("SELECT COUNT(*) FROM stores"))
    store_count = result.scalar()

    # Using ORM queries
    stores = await session.execute(select(Store).limit(10))
    store_list = stores.scalars().all()

    # Using repository pattern
    store_repo = StoreRepository(session)
    all_stores = await store_repo.get_all(skip=0, limit=50)

    # Creating new records
    new_store_data = {
        "store_code": "ST999",
        "name": "Test Store",
        "city": "São Paulo",
        "state": "SP"
    }
    new_store = await store_repo.create(new_store_data)

    # Remember to commit the session
    await session.commit()

    return store_count, store_list, all_stores, new_store
