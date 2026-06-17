from datetime import datetime
from typing import Optional

from pydantic import BaseModel

# Создание объявления
class AdvertisementCreate(BaseModel):
    title: str
    description: str
    price: int
    author: str

# Обновление объявления
class AdvertisementUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[int] = None
    author: Optional[str] = None

# Ответ клиенту
class AdvertisementResponse(BaseModel):
    id: int
    title: str
    description: str
    price: int
    author: str
    created_at: datetime

    class Config:
        from_attributes = True