from typing import Optional

from pydantic import BaseModel, ConfigDict


class UserUpdate(BaseModel):
    username: Optional[str] = None


class UserOut(BaseModel):
    id: int
    username: str
    role: str

    model_config = ConfigDict(from_attributes=True)
