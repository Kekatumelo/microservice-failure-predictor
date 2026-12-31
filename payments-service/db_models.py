from sqlalchemy import Column, Integer, Numeric, String
from database import Base 

class Payment(Base):
    __tablename__ = "Payments"

    payment_id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False) 
    status = Column(String, nullable=False, default="pending")