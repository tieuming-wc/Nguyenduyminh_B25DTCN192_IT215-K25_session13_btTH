from sqlalchemy.orm import Session
from model import MenuItem
from schemas import MenuItemCreate, MenuItemUpdate

def get_all(db: Session):
    return db.query(MenuItem).all()

def get_by_id(db: Session, item_id: int):
    return db.query(MenuItem).filter(MenuItem.id == item_id).first()

def get_by_code(db: Session, dish_code: str):
    return db.query(MenuItem).filter(MenuItem.dish_code == dish_code).first()

def create(db: Session, data: MenuItemCreate):
    new_item = MenuItem(**data.model_dump())
    try:
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return new_item
    except Exception as e:
        db.rollback()
        raise e

def update(db: Session, item_id: int, data: MenuItemUpdate):
    item = get_by_id(db, item_id)
    if not item:
        return None
    try:
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(item, key, value)
        db.commit()
        db.refresh(item)
        return item
    except Exception as e:
        db.rollback()
        raise e

def delete(db: Session, item_id: int):
    item = get_by_id(db, item_id)
    if not item:
        return None
    try:
        db.delete(item)
        db.commit()
        return item
    except Exception as e:
        db.rollback()
        raise e