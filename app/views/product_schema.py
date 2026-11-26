from pydantic import BaseModel , Field

class ProductBase(BaseModel):
    name:str = Field(...,min_length=1,max_length=100)
    price: float = Field(..., gt=0, allow_inf_nan=False)
    stock: int = Field(..., ge=0, strict=True)

class ProductCreate(ProductBase):
    pass

class ProductUpdate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: int

    class Config:
        from_attributes = True