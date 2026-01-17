from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.user import UserOut, UserUpdate
from app.services.user_service import update_user

router = APIRouter(tags=["profile"])


@router.put("/profile/{user_id}", response_model=UserOut)
def update_profile(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    x_user_id: int = Header(..., alias="X-User-Id"),
):
    if x_user_id != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    user = update_user(db, user_id, payload.model_dump(exclude_unset=True))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
