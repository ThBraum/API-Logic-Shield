from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool

DATABASE_URL = "sqlite+pysqlite:///:memory:"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def init_db() -> None:
    from app.models.invoice import Invoice
    from app.models.user import User

    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        if session.query(User).count() == 0:
            user1 = User(id=1, username="alice", role="user")
            user2 = User(id=2, username="bob", role="user")
            session.add_all([user1, user2])
            session.flush()

            invoice1 = Invoice(
                id=1, user_id=1, amount=199.90, description="Curso DevSecOps"
            )
            invoice2 = Invoice(
                id=2, user_id=2, amount=999.00, description="Assinatura Pro"
            )
            session.add_all([invoice1, invoice2])
            session.commit()
    finally:
        session.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
