from pydantic import BaseModel

#Request Model
class CreateProduct(BaseModel):
  product_id:int
  product_name:str
  quantity:int
  price:float
class ReadProductRequest(BaseModel):
  product_id:str

class InventoryUpdate(BaseModel):
  product_id:int
  quantity:int

class DeleteProductRequest(BaseModel):
  product_name:int
#Response Model
class ProductDetails(BaseModel):
  product_id:int
  product_name:str
  quantity:int
  price:float


