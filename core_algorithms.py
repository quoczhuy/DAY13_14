import re

raw_products = [
    {"product_code": "P301", "name": "Laptop Dell XPS", "price": 25000000, "stock": 10, "status": "available"},
    {"product_code": " p101 ", "name": "Chuột Logitech", "price": 500000, "stock": 50, "status": "available"},
    {"product_code": "P202", "name": "Màn hình LG 27", "price": 6000000, "stock": 0, "status": "out_of_stock"},
    {"product_code": "P102", "name": "Bàn phím Cơ", "price": 1200000, "stock": 15, "status": "available"},
    {"product_code": "P302", "name": "Tai nghe Sony", "price": 3500000, "stock": 8, "status": "available"}
]

raw_orders = [
    {"order_code": "ORD001", "customer": "Nguyễn Văn A", "amount": 15000000, "status": "COMPLETED"},
    {"order_code": "ORD002", "customer": "Trần Thị B", "amount": 2500000, "status": "COMPLETED"},
    {"order_code": "ORD003", "customer": "Lê Văn C", "amount": 8000000, "status": "PENDING"},
    {"order_code": "ORD004", "customer": "Phạm Văn D", "amount": 45000000, "status": "COMPLETED"}
]

#chuan hoa du lieu theo de
def clean_and_validate(products):
    valid_product = []
    patten = re.compile(r'^[Pp]\d{3}$')
    for p in products:
        clean_code = str(p.get("product_code","")).strip().upper()
        if patten.match(clean_code):
            p[products]=clean_code
            valid_product.append(p)
    return valid_product

#tim kiem nhi phan
def binary_search_product(products,target_code):
    left,right =0,len(products)-1
    while left <= right:
        mid = (left+right)//2
        if products[mid]["product_code"] == target_code:
            return products[mid]
        elif products[mid]["product_code"]< target_code:
            mid = left+1
        else:
            mid = right-1
    return None

#sap xep
def sap_xep(products):
    n=len(products)
    for i in range(n):
        for j in range(0,n-i-1):
            if products[j]["price"] < products[j+1]["price"]:
                products[j],products[j+1]=products[j+1],products[j]
        return products

#thong ke du lieu
def analyze_order_stats(orders):
    total_revenue = sum(o["amount"] for o in orders if o["status"]=="COMPLETED")
