import os
import requests
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from decimal import Decimal

from app.database import get_db
from app.models import Order
from app.schemas import OrderCreate, OrderResponse


USER_SERVICE_URL = os.getenv(
    "USER_SERVICE_URL", "http://localhost:8001"
)

PRODUCT_SERVICE_URL = os.getenv(
    "PRODUCT_SERVICE_URL", "http://localhost:8002"
)

app = FastAPI(
    title="Order Service",
    description="Order management microservice",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "healthy", "service": "order-service"}


@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(order_data: OrderCreate, db: Session = Depends(get_db)):

    # Validate user
    try:
        user_response = requests.get(
            f"{USER_SERVICE_URL}/users/{order_data.user_id}",
            timeout=5
        )
    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="User service unavailable"
        )

    if user_response.status_code == 404:
        raise HTTPException(status_code=404, detail="User not found")

    if user_response.status_code != 200:
        raise HTTPException(status_code=502, detail="User service error")

    # Validate product
    try:
        product_response = requests.get(
            f"{PRODUCT_SERVICE_URL}/products/{order_data.product_id}",
            timeout=5
        )
    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Product service unavailable"
        )

    if product_response.status_code == 404:
        raise HTTPException(status_code=404, detail="Product not found")

    if product_response.status_code != 200:
        raise HTTPException(status_code=502, detail="Product service error")

    product = product_response.json()

    if not product["is_active"]:
        raise HTTPException(status_code=400, detail="Product is inactive")

    if product["stock"] < order_data.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    total_price = Decimal(str(product["price"])) * order_data.quantity
    db_order = Order(
        user_id=order_data.user_id,
        product_id=order_data.product_id,
        quantity=order_data.quantity,
        total_price=total_price,
        status="PENDING"
    )

    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    return db_order


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):

    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order


@app.get("/orders", response_model=list[OrderResponse])
def list_orders(db: Session = Depends(get_db)):
    return db.query(Order).order_by(Order.id.desc()).all()