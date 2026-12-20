from pydantic import BaseModel, Field
from typing import Optional, List, Literal

class EvidenceRef(BaseModel):
    document: str
    page: Optional[int] = None
    field: Optional[str] = None
    quote: Optional[str] = None

class LineItem(BaseModel):
    description: str
    quantity: Optional[str] = None
    unit_price: Optional[str] = None
    discount: Optional[str] = None
    tax: Optional[str] = None
    amount: Optional[str] = None
    evidence: List[EvidenceRef] = Field(default_factory=list)

class InvoiceRecord(BaseModel):
    supplier: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    currency: Optional[str] = None
    trn: Optional[str] = None
    subtotal: Optional[str] = None
    tax_total: Optional[str] = None
    grand_total: Optional[str] = None
    line_items: List[LineItem] = Field(default_factory=list)
    evidence: List[EvidenceRef] = Field(default_factory=list)
    approval_status: Literal['draft','needs_review','approved','rejected'] = 'draft'

class ValidationFinding(BaseModel):
    code: str
    severity: Literal['info','warning','error']
    message: str
    field: Optional[str] = None
