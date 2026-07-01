from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

products_db = [
    {"id": 101, "name": "Bàn phím cơ", "stock": 5, "price": 1200000.0},
    {"id": 102, "name": "Chuột Gaming", "stock": 2, "price": 600000.0}
]
orders_db = []
order_id_counter = 0  # Trình đếm tự động tăng cho ID đơn hàng

class OrderCreateRequest(BaseModel):
    product_id: int
    quantity: int = Field(..., description="Số lượng sản phẩm muốn mua")

class OrderResponseDetail(BaseModel):
    id: int
    product_id: int
    quantity: int
    total_price: float

class OrderCreateResponse(BaseModel):
    message: str
    order: OrderResponseDetail

@app.get("/products")
def get_all_products():
    return products_db

@app.get("/orders")
def get_all_orders():
    return orders_db

# API CHÍNH: Khởi tạo Đơn hàng mới
@app.post(
    "/orders", 
    status_code=status.HTTP_201_CREATED, 
    response_model=OrderCreateResponse
)
def create_order(request_data: OrderCreateRequest):
    global order_id_counter
    
    if request_data.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Số lượng mua phải lớn hơn 0"
        )
    
    # BƯỚC THỦ TỤC: Tìm kiếm sản phẩm trong database
    product = next((p for p in products_db if p["id"] == request_data.product_id), None)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sản phẩm không tồn tại trong hệ thống"
        )
        
    if request_data.quantity > product["stock"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sản phẩm không đủ số lượng trong kho"
        )
        
    product["stock"] -= request_data.quantity
    
    total_price = request_data.quantity * product["price"]
    
    order_id_counter += 1
    new_order = {
        "id": order_id_counter,
        "product_id": request_data.product_id,
        "quantity": request_data.quantity,
        "total_price": total_price
    }
    orders_db.append(new_order)
    
    return {
        "message": "Tạo đơn hàng thành công",
        "order": new_order
    }