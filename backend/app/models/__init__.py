"""
Pydantic models for API request/response validation.

This module contains all Pydantic models used for data validation,
serialization, and API documentation.
"""

from datetime import datetime, date, time
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, EmailStr, validator, Field


# Base models
class BaseModelWithTimestamps(BaseModel):
    """Base model with timestamp fields."""
    created_at: datetime
    updated_at: datetime


# Store models
class StoreBase(BaseModel):
    """Base store model."""
    store_code: str = Field(..., max_length=20)
    name: str = Field(..., max_length=100)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=50)
    state: Optional[str] = Field(None, max_length=20)
    country: str = Field(default="Brazil", max_length=50)
    postal_code: Optional[str] = Field(None, max_length=10)
    manager_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None


class StoreCreate(StoreBase):
    """Store creation model."""
    pass


class StoreUpdate(BaseModel):
    """Store update model."""
    name: Optional[str] = Field(None, max_length=100)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=50)
    state: Optional[str] = Field(None, max_length=20)
    manager_name: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None


class Store(StoreBase, BaseModelWithTimestamps):
    """Complete store model."""
    id: int

    class Config:
        orm_mode = True


# Sales Channel models
class SalesChannelBase(BaseModel):
    """Base sales channel model."""
    channel_code: str = Field(..., max_length=20)
    name: str = Field(..., max_length=50)
    description: Optional[str] = None
    commission_rate: Decimal = Field(default=0.0000, ge=0, le=1)
    is_active: bool = Field(default=True)


class SalesChannel(SalesChannelBase, BaseModelWithTimestamps):
    """Complete sales channel model."""
    id: int

    class Config:
        orm_mode = True


# Product models
class ProductBase(BaseModel):
    """Base product model."""
    product_code: str = Field(..., max_length=50)
    name: str = Field(..., max_length=200)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=50)
    brand: Optional[str] = Field(None, max_length=50)
    unit_price: Decimal = Field(..., gt=0)
    cost_price: Optional[Decimal] = Field(None, ge=0)
    barcode: Optional[str] = Field(None, max_length=50)
    weight: Optional[Decimal] = Field(None, ge=0)
    dimensions: Optional[str] = Field(None, max_length=50)
    is_active: bool = Field(default=True)


class Product(ProductBase, BaseModelWithTimestamps):
    """Complete product model."""
    id: int

    class Config:
        orm_mode = True


# Customer models
class CustomerBase(BaseModel):
    """Base customer model."""
    customer_code: str = Field(..., max_length=20)
    first_name: str = Field(..., max_length=50)
    last_name: str = Field(..., max_length=50)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = Field(None, max_length=10)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=50)
    state: Optional[str] = Field(None, max_length=20)
    postal_code: Optional[str] = Field(None, max_length=10)
    registration_date: date = Field(default_factory=date.today)
    is_active: bool = Field(default=True)


class Customer(CustomerBase, BaseModelWithTimestamps):
    """Complete customer model."""
    id: int

    class Config:
        orm_mode = True


# Sale models
class SaleItemBase(BaseModel):
    """Base sale item model."""
    product_id: int
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., gt=0)
    discount_amount: Decimal = Field(default=0.00, ge=0)
    total_amount: Decimal = Field(..., ge=0)


class SaleItem(SaleItemBase):
    """Complete sale item model."""
    id: int
    sale_id: int
    created_at: datetime

    class Config:
        orm_mode = True


class SaleBase(BaseModel):
    """Base sale model."""
    sale_code: str = Field(..., max_length=30)
    store_id: int
    channel_id: int
    customer_id: int
    sale_date: date
    sale_time: Optional[time] = None
    total_amount: Decimal = Field(..., ge=0)
    discount_amount: Decimal = Field(default=0.00, ge=0)
    tax_amount: Decimal = Field(default=0.00, ge=0)
    net_amount: Decimal = Field(..., ge=0)
    payment_method: Optional[str] = Field(None, max_length=20)
    payment_status: str = Field(default="completed", max_length=20)
    notes: Optional[str] = None


class SaleCreate(SaleBase):
    """Sale creation model."""
    items: List[SaleItemBase] = Field(..., min_items=1)


class Sale(SaleBase, BaseModelWithTimestamps):
    """Complete sale model."""
    id: int
    items: Optional[List[SaleItem]] = None

    class Config:
        orm_mode = True


# Response models
class PaginatedResponse(BaseModel):
    """Paginated response model."""
    total: int
    skip: int
    limit: int


class StoreListResponse(PaginatedResponse):
    """Store list response model."""
    data: List[Store]


class ProductListResponse(PaginatedResponse):
    """Product list response model."""
    data: List[Product]


class CustomerListResponse(PaginatedResponse):
    """Customer list response model."""
    data: List[Customer]


class SaleListResponse(PaginatedResponse):
    """Sale list response model."""
    data: List[Sale]


# Analytics models
class SalesSummary(BaseModel):
    """Sales analytics summary model."""
    total_sales: int
    total_revenue: Decimal
    avg_ticket_size: Decimal
    unique_customers: int
    active_stores: int


class TopStore(BaseModel):
    """Top performing store model."""
    store_id: int
    name: str
    revenue: Decimal
    transactions: int


class SalesAnalytics(BaseModel):
    """Sales analytics response model."""
    period_days: int
    summary: SalesSummary
    top_stores: List[TopStore]


# Top Products Analytics models
class TopProductsRequest(BaseModel):
    """Request model for top products analytics."""
    start_date: Optional[date] = Field(
        None, description="Start date for analysis (YYYY-MM-DD)")
    end_date: Optional[date] = Field(
        None, description="End date for analysis (YYYY-MM-DD)")
    channel: Optional[str] = Field(None, description="Sales channel filter")
    store_id: Optional[int] = Field(None, description="Store ID filter")
    limit: int = Field(
        10, ge=1, le=100, description="Number of top products to return")

    @validator('end_date')
    def end_date_must_be_after_start_date(cls, v, values):
        """Validate that end_date is after start_date."""
        if 'start_date' in values and values['start_date'] and v:
            if v < values['start_date']:
                raise ValueError('end_date must be after start_date')
        return v


class TopProduct(BaseModel):
    """Top product analytics model."""
    product_id: int
    product_code: str
    product_name: str
    category: Optional[str] = None
    brand: Optional[str] = None
    total_orders: int = Field(...,
                              description="Total number of orders containing this product")
    total_quantity: int = Field(..., description="Total quantity sold")
    total_revenue: Decimal = Field(..., description="Total revenue generated")
    avg_price: Decimal = Field(..., description="Average selling price")
    avg_order_quantity: Decimal = Field(...,
                                        description="Average quantity per order")

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class TopProductsResponse(BaseModel):
    """Response model for top products analytics."""
    data: List[TopProduct]
    filters: TopProductsRequest
    total_products_analyzed: int
    analysis_period: Optional[str] = None

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


# Delivery Time Analytics models
class DeliveryTimeByRegion(BaseModel):
    """Delivery time analytics by region model."""
    region: str = Field(..., description="Region name (city or state)")
    total_deliveries: int = Field(...,
                                  description="Total number of deliveries")
    avg_delivery_days: Decimal = Field(...,
                                       description="Average delivery time in days")
    min_delivery_days: int = Field(...,
                                   description="Minimum delivery time in days")
    max_delivery_days: int = Field(...,
                                   description="Maximum delivery time in days")
    median_delivery_days: Decimal = Field(...,
                                          description="Median delivery time in days")

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class DeliveryTimeResponse(BaseModel):
    """Response model for delivery time analytics."""
    data: List[DeliveryTimeByRegion]
    analysis_period: str
    total_deliveries_analyzed: int
    overall_avg_delivery_days: Decimal

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


# Inactive Customers Analytics models
class InactiveCustomer(BaseModel):
    """Inactive customer model."""
    customer_id: int
    customer_code: str
    customer_name: str = Field(..., description="Full customer name")
    email: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    total_orders: int = Field(..., description="Total historical orders")
    total_spent: Decimal = Field(..., description="Total amount spent")
    avg_order_value: Decimal = Field(..., description="Average order value")
    last_purchase_date: date = Field(..., description="Date of last purchase")
    days_since_last_purchase: int = Field(...,
                                          description="Days since last purchase")
    customer_segment: str = Field(..., description="Customer value segment")

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class InactiveCustomersResponse(BaseModel):
    """Response model for inactive customers analytics."""
    data: List[InactiveCustomer]
    total_inactive_customers: int
    analysis_criteria: dict
    segments_summary: dict

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


# Sales Trends Analytics models
class DailySalesTrend(BaseModel):
    """Daily sales trend model."""
    date: date
    channel_code: str
    channel_name: str
    daily_revenue: Decimal = Field(..., description="Revenue for the day")
    daily_orders: int = Field(..., description="Number of orders for the day")
    avg_ticket_size: Decimal = Field(...,
                                     description="Average order value for the day")

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


class PeriodComparison(BaseModel):
    """Period comparison model."""
    current_period: dict = Field(..., description="Current period metrics")
    previous_period: dict = Field(..., description="Previous period metrics")
    growth_metrics: dict = Field(..., description="Growth and change metrics")


class SalesTrendsResponse(BaseModel):
    """Response model for sales trends analytics."""
    current_period_trends: List[DailySalesTrend]
    previous_period_trends: List[DailySalesTrend]
    period_comparison: PeriodComparison
    analysis_info: dict

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v)
        }


# Health check models
class HealthCheck(BaseModel):
    """Health check response model."""
    status: str
    timestamp: datetime
    version: str
    service: str
    environment: str


class DatabaseHealth(BaseModel):
    """Database health check model."""
    status: str
    connection_pool: str
