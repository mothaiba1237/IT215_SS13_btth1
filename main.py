from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

from database import engine, Base, get_db
from model import MenuItem
from menu_item_service import (
    MenuItemCreate,
    MenuItemUpdate,
    MenuItemResponse
)

Base.metadata.create_all(bind=engine)

app = FastAPI()


def api_response(statusCode, message, error, data, path):
    return {
        "statusCode": statusCode,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


@app.post("/menu-items")
def create_item(
    item: MenuItemCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        existed = db.query(MenuItem).filter(
            MenuItem.dish_code == item.dish_code
        ).first()

        if existed:
            return JSONResponse(
                status_code=400,
                content=api_response(
                    400,
                    "Dish code already exists",
                    "Bad Request",
                    None,
                    request.url.path
                )
            )

        menu = MenuItem(**item.model_dump())

        db.add(menu)
        db.commit()
        db.refresh(menu)

        return JSONResponse(
            status_code=201,
            content=api_response(
                201,
                "Thêm món ăn thành công",
                None,
                MenuItemResponse.model_validate(menu).model_dump(),
                request.url.path
            )
        )

    except Exception:
        db.rollback()

        return JSONResponse(
            status_code=500,
            content=api_response(
                500,
                "Internal Server Error",
                "Database Error",
                None,
                request.url.path
            )
        )


@app.get("/menu-items")
def get_all(
    request: Request,
    db: Session = Depends(get_db)
):
    items = db.query(MenuItem).all()

    return api_response(
        200,
        "Lấy danh sách thành công",
        None,
        [MenuItemResponse.model_validate(i).model_dump() for i in items],
        request.url.path
    )


@app.get("/menu-items/{item_id}")
def get_one(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    item = db.query(MenuItem).filter(MenuItem.id == item_id).first()

    if not item:
        return JSONResponse(
            status_code=404,
            content=api_response(
                404,
                "Menu item not found",
                "Not Found",
                None,
                request.url.path
            )
        )

    return api_response(
        200,
        "Lấy thông tin thành công",
        None,
        MenuItemResponse.model_validate(item).model_dump(),
        request.url.path
    )


@app.put("/menu-items/{item_id}")
def update_item(
    item_id: int,
    item: MenuItemUpdate,
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        menu = db.query(MenuItem).filter(
            MenuItem.id == item_id
        ).first()

        if not menu:
            return JSONResponse(
                status_code=404,
                content=api_response(
                    404,
                    "Menu item not found",
                    "Not Found",
                    None,
                    request.url.path
                )
            )

        if item.dish_code:
            existed = db.query(MenuItem).filter(
                MenuItem.dish_code == item.dish_code,
                MenuItem.id != item_id
            ).first()

            if existed:
                return JSONResponse(
                    status_code=400,
                    content=api_response(
                        400,
                        "Dish code already exists",
                        "Bad Request",
                        None,
                        request.url.path
                    )
                )

        update_data = item.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(menu, key, value)

        db.commit()
        db.refresh(menu)

        return api_response(
            200,
            "Cập nhật món ăn thành công",
            None,
            MenuItemResponse.model_validate(menu).model_dump(),
            request.url.path
        )

    except Exception:
        db.rollback()

        return JSONResponse(
            status_code=500,
            content=api_response(
                500,
                "Internal Server Error",
                "Database Error",
                None,
                request.url.path
            )
        )


@app.delete("/menu-items/{item_id}")
def delete_item(
    item_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        item = db.query(MenuItem).filter(
            MenuItem.id == item_id
        ).first()

        if not item:
            return JSONResponse(
                status_code=404,
                content=api_response(
                    404,
                    "Menu item not found",
                    "Not Found",
                    None,
                    request.url.path
                )
            )

        db.delete(item)
        db.commit()

        return api_response(
            200,
            "Xóa món ăn thành công",
            None,
            None,
            request.url.path
        )

    except Exception:
        db.rollback()

        return JSONResponse(
            status_code=500,
            content=api_response(
                500,
                "Internal Server Error",
                "Database Error",
                None,
                request.url.path
            )
        )