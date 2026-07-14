from pydantic import BaseModel, Field, field_validator
from typing import Literal

class MenuItemBase(BaseModel):
    dish_code: str = Field(..., min_length=1, description="Mã món ăn không được để trống")
    dish_name: str = Field(..., min_length=1, description="Tên món ăn không được để trống")
    calorie_count: int = Field(..., gt=0, description="Hàm lượng calo phải lớn hơn 0")
    price: float = Field(..., gt=0.0, description="Đơn giá phải lớn hơn 0")
    status: Literal["AVAILABLE", "OUT_OF_STOCK"] = "AVAILABLE"

class MenuItemCreate(MenuItemBase):
    pass

class MenuItemUpdate(MenuItemBase):
    pass

class MenuItemResponse(BaseModel):
    id: int
    dish_code: str
    dish_name: str
    calorie_count: int
    price: float
    status: str

    class Config:
        from_attributes = True