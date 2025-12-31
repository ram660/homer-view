"""
Database models for users, guides, and transactions
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from db_config import Base
from datetime import datetime

class User(Base):
    """User model with authentication and usage tracking"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)  # User's full name
    phone_number = Column(String, nullable=True)  # User's phone number
    created_at = Column(DateTime, default=datetime.utcnow)
    total_spent = Column(Float, default=0.0)
    usage_limit = Column(Float, default=5.0)  # $5 default limit
    is_active = Column(Boolean, default=True)

    def __repr__(self):
        return f"<User {self.email}>"

class Guide(Base):
    """Saved DIY guides"""
    __tablename__ = "guides"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    title = Column(String)
    project_type = Column(String)
    guide_json = Column(Text)  # Store entire guide as JSON
    cost = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Guide {self.title}>"

class Transaction(Base):
    """API usage transactions for billing"""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    operation = Column(String)  # 'guide_generation', 'transformation', etc.
    cost = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    details = Column(Text)  # JSON with additional info
    
    def __repr__(self):
        return f"<Transaction {self.operation} ${self.cost}>"
