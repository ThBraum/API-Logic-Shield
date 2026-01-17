from sqlalchemy.orm import Session

from app.models.user import User


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def update_user(db: Session, user_id: int, updates: dict) -> User | None:
    user = get_user_by_id(db, user_id)
    if not user:
        return None

    for key, value in updates.items():
        if value is not None and hasattr(user, key):
            setattr(user, key, value)

    db.add(user)
    db.commit()
    db.refresh(user)
    return user
