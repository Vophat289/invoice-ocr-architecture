from typing import Optional, List
from pydantic import BaseModel, Field


class InvoiceItem(BaseModel):
    name: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total: Optional[float] = None
    confidence: Optional[float] = None

class InvoiceData(BaseModel):
    invoice_type: str = "unknown"
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    seller: Optional[str] = None
    tax_code: Optional[str] = None
    items: List[InvoiceItem] = Field(default_factory=list)
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    grand_total: Optional[float] = None
    currency: str = "VND"