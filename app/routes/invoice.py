from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.invoice import InvoiceOut
from app.services.invoice_service import get_invoice_by_id

router = APIRouter(tags=["invoice"])


@router.get("/invoice/{invoice_id}", response_model=InvoiceOut)
def read_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    x_user_id: int = Header(..., alias="X-User-Id"),
):
    invoice = get_invoice_by_id(db, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if invoice.user_id != x_user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return invoice
