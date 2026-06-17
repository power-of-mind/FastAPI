from datetime import datetime
from fastapi import FastAPI
from fastapi import HTTPException
from fastapi import Depends

from sqlalchemy.orm import Session

from database import Base
from database import engine
from database import SessionLocal

from models import Advertisement

from schema import AdvertisementCreate
from schema import AdvertisementUpdate
from schema import AdvertisementResponse

app = FastAPI()

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

# Зависимости для БД
def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

# Создание объявления
@app.post("/advertisement")
def create_advertisement(
    ad: AdvertisementCreate,
    db: Session = Depends(get_db)
):
    advertisement = Advertisement(
        **ad.model_dump()
    )

    db.add(advertisement)
    db.commit()
    db.refresh(advertisement)

    return {"id": advertisement.id}

# Получение объявления
@app.get(
    "/advertisement/{advertisement_id}",
    response_model=AdvertisementResponse
)
def get_advertisement(
    advertisement_id: int,
    db: Session = Depends(get_db)
):
    advertisement = db.get(
        Advertisement,
        advertisement_id
    )

    if advertisement is None:
        raise HTTPException(
            status_code=404,
            detail="Advertisement not found"
        )

    return advertisement

# Частичное обновление
@app.patch("/advertisement/{advertisement_id}")
def update_advertisement(
    advertisement_id: int,
    ad: AdvertisementUpdate,
    db: Session = Depends(get_db)
):
    advertisement = db.get(
        Advertisement,
        advertisement_id
    )

    if advertisement is None:
        raise HTTPException(
            status_code=404,
            detail="Advertisement not found"
        )

    for field, value in ad.model_dump(
        exclude_unset=True
    ).items():
        setattr(
            advertisement,
            field,
            value
        )

    db.commit()

    return {"status": "updated"}

# Удаление объявления
@app.delete("/advertisement/{advertisement_id}")
def delete_advertisement(
    advertisement_id: int,
    db: Session = Depends(get_db)
):
    advertisement = db.get(
        Advertisement,
        advertisement_id
    )

    if advertisement is None:
        raise HTTPException(
            status_code=404,
            detail="Advertisement not found"
        )

    db.delete(advertisement)

    db.commit()

    return {"status": "deleted"}

# Поиск по полям
def search_advertisements(
    title: str | None = None,
    author: str | None = None,
    price: int | None = None,
    description: str | None = None,
    created_from: datetime | None = None,
    created_to: datetime | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Advertisement)

    if title:
        query = query.filter(
            Advertisement.title.ilike(f"%{title}%")
        )

    if author:
        query = query.filter(
            Advertisement.author.ilike(f"%{author}%")
        )

    if price:
        query = query.filter(
            Advertisement.price == price
        )

    # Фильтр по description
    if description:
        query = query.filter(
            Advertisement.description.ilike(f"%{description}%")
        )

    # Фильтр по created_at (диапазон)
    if created_from:
        query = query.filter(
            Advertisement.created_at >= created_from
        )

    if created_to:
        query = query.filter(
            Advertisement.created_at <= created_to
        )

    return query.all()
