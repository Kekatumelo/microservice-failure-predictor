from sqlalchemy import Column, Integer, String
from database import Base

class Order(Base):
    __tablename__ = "Orders"

    order_id = Column(Integer, primary_key=True, autoincrement=False)
    product_id = Column(Integer, nullable=False)
    quantity = Column(Integer, nullable=False)
    customer_id = Column(Integer, nullable=False)
    status = Column(String, nullable=False, default="pending")