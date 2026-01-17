from pydantic import BaseModel, ConfigDict


class InvoiceOut(BaseModel):
    id: int
    user_id: int
    amount: float
    description: str

    model_config = ConfigDict(from_attributes=True)
