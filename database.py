import os
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, BigInteger
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    telegram_id = Column(BigInteger, primary_key=True)  # BigInteger - Telegram ID katta
    username = Column(String, nullable=True)
    full_name = Column(String, nullable=False)
    language = Column(String, default='uz')
    created_at = Column(DateTime, default=datetime.utcnow)

    orders = relationship("Order", back_populates="user")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.telegram_id"), nullable=False)
    product_name = Column(String, nullable=False)
    amount = Column(Integer, nullable=False)
    diamonds = Column(Integer, nullable=False, default=0)
    player_id = Column(String, nullable=False)
    server_id = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, confirmed, payment_sent, completed, cancelled
    receipt_photo = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="orders")


def init_db():
    """Database yaratish va ulanish"""
    # Railway PostgreSQL URL olish
    DATABASE_URL = os.getenv("DATABASE_URL")

    # Local development uchun SQLite fallback
    if not DATABASE_URL:
        DATABASE_URL = "sqlite:///mlbb_bot.db"
        print("⚠️ PostgreSQL topilmadi, SQLite ishlatilmoqda (local development)")
    else:
        # Railway ba'zan postgres:// beradi, SQLAlchemy esa postgresql:// kutadi
        if DATABASE_URL.startswith("postgres://"):
            DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        print("✅ PostgreSQL ga ulandi (Railway)")

    # Engine yaratish
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,  # Connection'ni tekshirish
        pool_recycle=3600,  # Har 1 soatda connection yangilash
        echo=False  # SQL query'larni ko'rsatmaslik
    )

    # Jadvallarni yaratish
    Base.metadata.create_all(engine)

    # Session yaratish
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Global session
SessionLocal = init_db()