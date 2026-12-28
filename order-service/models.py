from pydantic import BaseModel

#Request Model
class NewOrder(BaseModel):
  order_id:int
  product_id:int
  quantity:int
  customer_id:int

class UpdateOrder(BaseModel):
  order_id:int
  quantity:int

#Response Model
class OrderDetails(BaseModel):
  order_id:int
  product_id:int
  quantity:int
  customer_id:int
  status:str