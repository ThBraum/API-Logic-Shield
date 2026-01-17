from sqlalchemy.orm import Session

from app.models.invoice import Invoice


def get_invoice_by_id(db: Session, invoice_id: int) -> Invoice | None:
    return db.get(Invoice, invoice_id)
