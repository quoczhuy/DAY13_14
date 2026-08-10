from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from schemas.ecommerce_schemas import StandardResponse, ProductCreate, ProductUpdate, OrderCreate, ProductResponse, OrderResponse
from services import ecommerce_service
from models.ecommerce_models import ProductModel, CategoryModel

router = APIRouter()

# API 1: Lấy danh sách sản phẩm
@router.get("/products/", response_model=StandardResponse)
def get_products_api(category_id: int = None, search: str = None, db: Session = Depends(get_db)):
    products = ecommerce_service.get_products(db, category_id, search)
    data = [ProductResponse.model_validate(p).model_dump() for p in products]
    return StandardResponse(statusCode=200, message="Lấy danh sách thành công", data=data)

# API 2: Thêm mới sản phẩm
@router.post("/products/", response_model=StandardResponse)
def create_product_api(product_in: ProductCreate, db: Session = Depends(get_db)):
    # Check trùng code
    exist_code = db.query(ProductModel).filter(ProductModel.product_code == product_in.product_code).first()
    if exist_code:
        return StandardResponse(statusCode=400, error="Bad Request", message="Mã sản phẩm đã tồn tại")
    
    # Check danh mục
    exist_cat = db.query(CategoryModel).filter(CategoryModel.id == product_in.category_id).first()
    if not exist_cat:
        return StandardResponse(statusCode=404, error="Not Found", message="Danh mục không tồn tại")
        
    new_p = ecommerce_service.create_product(db, product_in)
    return StandardResponse(statusCode=201, message="Tạo sản phẩm thành công", data=ProductResponse.model_validate(new_p).model_dump())

# API 3: Cập nhật sản phẩm
@router.put("/products/{id}", response_model=StandardResponse)
def update_product_api(id: int, product_in: ProductUpdate, db: Session = Depends(get_db)):
    updated_p = ecommerce_service.update_product(db, id, product_in)
    if not updated_p:
        return StandardResponse(statusCode=404, error="Not Found", message="Sản phẩm không tồn tại")
    return StandardResponse(statusCode=200, message="Cập nhật thành công", data=ProductResponse.model_validate(updated_p).model_dump())

# API 4: Đặt hàng với Transaction
@router.post("/orders/", response_model=StandardResponse)
def create_order_api(order_in: OrderCreate, db: Session = Depends(get_db)):
    try:
        new_order = ecommerce_service.create_order_transaction(db, order_in)
        return StandardResponse(
            statusCode=201, 
            message="Đặt hàng thành công", 
            data=OrderResponse.model_validate(new_order).model_dump()
        )
    except ValueError as e:
        return StandardResponse(statusCode=400, error="Stock Error", message=str(e))

# API 5: Xem chi tiết đơn hàng
@router.get("/orders/{id}", response_model=StandardResponse)
def get_order_api(id: int, db: Session = Depends(get_db)):
    order = ecommerce_service.get_order_detail(db, id)
    if not order:
        return StandardResponse(statusCode=404, error="Not Found", message="Không tìm thấy đơn hàng")
    return StandardResponse(statusCode=200, message="Thành công", data=OrderResponse.model_validate(order).model_dump())

# API 6: Xóa danh mục
@router.delete("/categories/{id}", response_model=StandardResponse)
def delete_category_api(id: int, db: Session = Depends(get_db)):
    res, msg = ecommerce_service.delete_category(db, id)
    if msg == "Not Found":
        return StandardResponse(statusCode=404, error="Not Found", message="Danh mục không tồn tại")
    if msg == "Constraint Error":
        return StandardResponse(statusCode=400, error="Constraint Error", message="Không thể xóa danh mục đang chứa sản phẩm")
        
    return StandardResponse(statusCode=200, message="Xóa danh mục thành công")