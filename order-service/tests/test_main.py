
import pytest
from decimal import Decimal
from datetime import datetime, timezone
from unittest.mock import patch, Mock

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db

TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield

def mock_user_response(status_code=200):
    response = Mock()
    response.status_code = status_code
    return response

def mock_product_response(status_code=200, stock=10, price="100.00"):
    response = Mock()
    response.status_code = status_code
    response.json.return_value = {
        "id": 1,
        "name": "Laptop",
        "price": price,
        "stock": stock,
        "is_active": True
    }
    return response

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "order-service"

@patch("app.main.requests.get")
def test_create_order(mock_get):
    mock_get.side_effect = [
        mock_user_response(),
        mock_product_response()
    ]

    response = client.post(
        "/orders",
        json={"user_id": 1, "product_id": 1, "quantity": 2}
    )

    assert response.status_code == 201
    assert response.json()["total_price"] == "200.00"
    assert response.json()["status"] == "PENDING"

@patch("app.main.requests.get")
def test_user_not_found(mock_get):
    mock_get.return_value = mock_user_response(404)

    response = client.post(
        "/orders",
        json={"user_id": 999, "product_id": 1, "quantity": 1}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

@patch("app.main.requests.get")
def test_product_not_found(mock_get):
    mock_get.side_effect = [
        mock_user_response(),
        mock_product_response(404)
    ]

    response = client.post(
        "/orders",
        json={"user_id": 1, "product_id": 999, "quantity": 1}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"

@patch("app.main.requests.get")
def test_insufficient_stock(mock_get):
    mock_get.side_effect = [
        mock_user_response(),
        mock_product_response(stock=1)
    ]

    response = client.post(
        "/orders",
        json={"user_id": 1, "product_id": 1, "quantity": 5}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Insufficient stock"

def test_get_nonexistent_order():
    response = client.get("/orders/999")
    assert response.status_code == 404

def test_list_orders_empty():
    response = client.get("/orders")
    assert response.status_code == 200
    assert response.json() == []
