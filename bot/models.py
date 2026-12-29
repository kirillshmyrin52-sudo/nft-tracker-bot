from sqlalchemy import Column, Integer, String, BigInteger, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship, DeclarativeBase
from datetime import datetime


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    telegram_id = Column(BigInteger, unique=True, index=True)
    username = Column(String(100), nullable=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Collection(Base):
    __tablename__ = "collections"

    id = Column(Integer, primary_key=True)
    name = Column(String(200))
    chain = Column(String(20))  # ton / ethereum
    contract_address = Column(String(100), index=True)
    slug = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    holders = relationship("Holder", back_populates="collection")


class Holder(Base):
    __tablename__ = "holders"

    id = Column(Integer, primary_key=True)
    collection_id = Column(Integer, ForeignKey("collections.id"))
    wallet = Column(String(100), index=True)
    balance = Column(Integer, default=1)
    telegram_id = Column(BigInteger, nullable=True)
    username = Column(String(100), nullable=True)
    last_seen = Column(DateTime, default=datetime.utcnow)

    collection = relationship("Collection", back_populates="holders")


class MonitoredWallet(Base):
    __tablename__ = "monitored_wallets"

    id = Column(Integer, primary_key=True)
    wallet = Column(String(100), unique=True, index=True)
    chain = Column(String(20))
    label = Column(String(100), nullable=True)
    added_by = Column(BigInteger)
    created_at = Column(DateTime, default=datetime.utcnow)
