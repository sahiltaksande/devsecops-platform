
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def override_get_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_product():
    response = client.post(
        "/products",
        json={
            "name": "Laptop",
            "description": "Development laptop",
            "price": 75000.00,
            "stock": 10
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Laptop"
    assert response.json()["stock"] == 10


def test_list_products():
    client.post(
        "/products",
        json={
            "name": "Keyboard",
            "description": "Mechanical keyboard",
            "price": 2500,
            "stock": 20
        }
    )

    response = client.get("/products")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_product():
    create_response = client.post(
        "/products",
        json={
            "name": "Mouse",
            "description": "Wireless mouse",
            "price": 1500,
            "stock": 15
        }
    )

    product_id = create_response.json()["id"]

    response = client.get(f"/products/{product_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Mouse"


def test_update_product():
    create_response = client.post(
        "/products",
        json={
            "name": "Monitor",
            "description": "24 inch monitor",
            "price": 12000,
            "stock": 5
        }
    )

    product_id = create_response.json()["id"]

    response = client.put(
        f"/products/{product_id}",
        json={"price": 11000, "stock": 8}
    )

    assert response.status_code == 200
    assert float(response.json()["price"]) == 11000
    assert response.json()["stock"] == 8


def test_delete_product():
    create_response = client.post(
        "/products",
        json={
            "name": "Headphones",
            "description": "Wireless headphones",
            "price": 3000,
            "stock": 12
        }
    )

    product_id = create_response.json()["id"]

    response = client.delete(f"/products/{product_id}")

    assert response.status_code == 204

    # Soft-deleted products should disappear from active listings.
    response = client.get("/products")
    assert response.json() == []


def test_get_nonexistent_product():
    response = client.get("/products/999")

    assert response.status_code == 404
