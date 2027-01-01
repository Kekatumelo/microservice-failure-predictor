from database import Base
from sqlalchemy import  Column,Float,Integer,String,ForeignKey

class Products(Base):
  __tablename__ = "Inventory"

  product_id = Column(Integer,primary_key=True,nullable=False,index=True,autoincrement=True)
  product_name = Column(String,nullable=False)
  quantity=Column(Integer,nullable = False)
  price = Column(Float,nullable = False)

class Reservation(Base):
  __tablename__ = "Reservations"

  reservation_id = Column(Integer, primary_key=True, index=True,autoincrement=True)
  order_id = Column(Integer, nullable=False)
  product_id = Column(Integer, ForeignKey("Inventory.product_id"), nullable=False)
  quantity = Column(Integer, nullable=False)
  status = Column(String, default="reserved", nullable=False)