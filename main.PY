from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import service
import schemas
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Hệ thống Quản lý Suất ăn Công nghiệp")

def make_response(status_code: int, message: str, path: str, data=None, error=None):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "error": error,
            "data": data,
            "path": path,
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        }
    )

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):

    error_mapping = {400: "Bad Request", 404: "Not Found", 500: "Internal Server Error"}
    error_name = error_mapping.get(exc.status_code, "Error")
    return make_response(
        status_code=exc.status_code,
        message=exc.detail,
        error=error_name,
        path=request.url.path
    )

@app.post("/menu-items", tags=["Suất ăn"])
def create_menu_item(request: Request, item_data: schemas.MenuItemCreate, db: Session = Depends(get_db)):
    if service.get_by_code(db, item_data.dish_code):
        raise HTTPException(status_code=400, detail="Mã món ăn (dish_code) đã tồn tại trên hệ thống!")
    
    new_item = service.create(db, item_data)
    response_data = schemas.MenuItemResponse.from_attributes(new_item).model_dump()
    return make_response(
        status_code=status.HTTP_201_CREATED,
        message="Thêm món ăn mới thành công",
        data=response_data,
        path=request.url.path
    )


@app.get("/menu-items", tags=["Suất ăn"])
def get_all_menu_items(request: Request, db: Session = Depends(get_db)):
    items = service.get_all(db)
    response_data = [schemas.MenuItemResponse.from_attributes(i).model_dump() for i in items]
    return make_response(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách món ăn thành công",
        data=response_data,
        path=request.url.path
    )


@app.get("/menu-items/{item_id}", tags=["Suất ăn"])
def get_menu_item_detail(item_id: int, request: Request, db: Session = Depends(get_db)):
    item = service.get_by_id(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    response_data = schemas.MenuItemResponse.from_attributes(item).model_dump()
    return make_response(
        status_code=status.HTTP_200_OK,
        message="Lấy chi tiết món ăn thành công",
        data=response_data,
        path=request.url.path
    )


@app.put("/menu-items/{item_id}", tags=["Suất ăn"])
def update_menu_item(item_id: int, request: Request, item_data: schemas.MenuItemUpdate, db: Session = Depends(get_db)):

    existing_item = service.get_by_id(db, item_id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    conflict_item = service.get_by_code(db, item_data.dish_code)
    if conflict_item and conflict_item.id != item_id:
        raise HTTPException(status_code=400, detail="Mã món ăn đã được sử dụng bởi món ăn khác!")

    updated_item = service.update(db, item_id, item_data)
    response_data = schemas.MenuItemResponse.from_attributes(updated_item).model_dump()
    return make_response(
        status_code=status.HTTP_200_OK,
        message="Cập nhật món ăn thành công",
        data=response_data,
        path=request.url.path
    )


@app.delete("/menu-items/{item_id}", tags=["Suất ăn"])
def delete_menu_item(item_id: int, request: Request, db: Session = Depends(get_db)):
    deleted_item = service.delete(db, item_id)
    if not deleted_item:
        raise HTTPException(status_code=404, detail="Menu item not found")
        
    return make_response(
        status_code=status.HTTP_200_OK,
        message="Xóa món ăn thành công",
        data=None,
        path=request.url.path
    )