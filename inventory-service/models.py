from pydantic import BaseModel

#Request Model
class CreateProduct(BaseModel):
  product_id:int
  product_name:str
  quantity:int
  price:float

class InventoryUpdate(BaseModel):
  product_id:int
  quantity:int

class CreateReservation(BaseModel):
  order_id:int
  product_id:int
  quantity:int
#Response Model
class ProductDetails(BaseModel):
  product_id:int
  product_name:str
  quantity:int
  price:float

class ReturnReservation(BaseModel):
  order_id:int
  product_id:int
  quantity:int
  status:str


