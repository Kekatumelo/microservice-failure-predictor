from pydantic import BaseModel 

class PaymentRequest(BaseModel):
  payment_id:int
  order_id:int
  amount:float
class PaymentDetails(BaseModel):
  payment_id:int
  order_id:int
  amount:float
  status:str