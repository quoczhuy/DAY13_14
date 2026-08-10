from sqlalchemy.orm import Session
from sqlalchemy import or_
from models.ecommerce_models import ProductModel, OrderModel, OrderItemModel, CategoryModel
from schemas.ecommerce_schemas import ProductCreate, ProductUpdate, OrderCreate
import uuid

def get_products(db: Session, category_id: int = None, search: str = None):
    query = db.query(ProductModel)
    if category_id:
        query = query.filter(ProductModel.category_id == category_id)
    if search:
        search_term = f"%{search}%"
        query = query.filter(or_(ProductModel.name.ilike(search_term), ProductModel.product_code.ilike(search_term)))
    return query.all()

def create_product(db: Session, p_in: ProductCreate):
    new_product = ProductModel(**p_in.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

def update_product(db: Session, p_id: int, p_in: ProductUpdate):
    db_product = db.query(ProductModel).filter(ProductModel.id == p_id).first()
    if not db_product:
        return None
    update_data = p_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product

def create_order_transaction(db: Session, order_in: OrderCreate):
    # Tạo mã đơn hàng ngẫu nhiên
    order_code = f"ORD-{uuid.uuid4().hex[:6].upper()}"
    new_order = OrderModel(order_code=order_code, customer_name=order_in.customer_name, status="COMPLETED")
    
    db.add(new_order)
    db.flush() # Lưu tạm vào RAM để lấy được new_order.id, chưa commit xuống ổ cứng
    
    total_amount = 0.0
    
    try:
        for item in order_in.items:
            # Lấy sản phẩm hiện tại
            product = db.query(ProductModel).filter(ProductModel.id == item.product_id).first()
            
            # Logic: Kiểm tra tồn kho
            if not product or product.stock_quantity < item.quantity:
                raise ValueError(f"Sản phẩm ID {item.product_id} không đủ số lượng tồn kho hoặc không tồn tại.")
            
            # Trừ tồn kho
            product.stock_quantity -= item.quantity
            
            # Tính tiền
            unit_price = product.price
            total_amount += unit_price * item.quantity
            
            # Tạo chi tiết đơn hàng
            new_item = OrderItemModel(
                order_id=new_order.id,
                product_id=product.id,
                quantity=item.quantity,
                unit_price=unit_price
            )
            db.add(new_item)
        
        new_order.total_amount = total_amount
        db.commit() # Nếu mọi thứ suôn sẻ, chốt sổ toàn bộ thao tác
        db.refresh(new_order)
        return new_order
        
    except Exception as e:
        db.rollback() # Nếu có bất kỳ lỗi gì (hết hàng), hủy bỏ toàn bộ quá trình, trả kho lại như cũ
        raise e

def get_order_detail(db: Session, order_id: int):
    return db.query(OrderModel).filter(OrderModel.id == order_id).first()

def delete_category(db: Session, cat_id: int):
    category = db.query(CategoryModel).filter(CategoryModel.id == cat_id).first()
    if not category:
        return None, "Not Found"
    
    # Kiểm tra xem danh mục có đang chứa sản phẩm nào không
    products_in_cat = db.query(ProductModel).filter(ProductModel.category_id == cat_id).count()
    if products_in_cat > 0:
        return None, "Constraint Error"
        
    db.delete(category)
    db.commit()
    return True, "Success"