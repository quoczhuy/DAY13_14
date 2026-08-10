from sqlalchemy import Column,String,Integer,Float,DateTime,ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class CategoryModel(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(255), nullable=True)

    products = relationship("ProductModel",back_populates="category")



class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_code = Column(String(10), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, default=0)
    category_id = Column(Integer,ForeignKey("categories.id"))

    category = relationship("CategoryModel", back_populates="product")
    order_item = relationship("OrderItemModel", back_populates="product")
 
   
class OrderModel(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_code = Column(String(20), unique=True, nullable=False)
    customer_name = Column(String(100), nullable=False)
    total_amount = Column(Float, default=0.0)
    status = Column(String(20), default="PENDING")
    created_at = Column(DateTime, default=datetime.utcnow)

    item = relationship("OrderItemMode", back_populates="order", cascade="all, detele-orphan")

    

class OrderItemModel(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)

    product = relationship("ProductModel", back_populates="order_item")
    order = relationship("OrderModel", back_populates="item")
