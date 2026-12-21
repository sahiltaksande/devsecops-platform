
import { useState } from "react";
import axios from "axios";
import "./App.css";

const API = {
  users: "/api/users",
  products: "/api/products",
  orders: "/api/orders",
};

function App() {
  const [message, setMessage] = useState("");

  const [user, setUser] = useState({
    username: "",
    email: "",
    password: "",
  });

  const [product, setProduct] = useState({
    name: "",
    description: "",
    price: "",
    stock: "",
  });

  const [order, setOrder] = useState({
    user_id: "",
    product_id: "",
    quantity: "",
  });

  const createUser = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post(`${API.users}/users`, user);
      setMessage(`User created successfully! ID: ${res.data.id}`);
    } catch (err) {
      setMessage(err.response?.data?.detail || "User creation failed");
    }
  };

  const createProduct = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post(`${API.products}/products`, {
        ...product,
        price: Number(product.price),
        stock: Number(product.stock),
      });
      setMessage(`Product created successfully! ID: ${res.data.id}`);
    } catch (err) {
      setMessage(err.response?.data?.detail || "Product creation failed");
    }
  };

  const createOrder = async (e) => {
    e.preventDefault();
    try {
      const res = await axios.post(`${API.orders}/orders`, {
        user_id: Number(order.user_id),
        product_id: Number(order.product_id),
        quantity: Number(order.quantity),
      });
      setMessage(`Order created successfully! ID: ${res.data.id}`);
    } catch (err) {
      setMessage(err.response?.data?.detail || "Order creation failed");
    }
  };

  return (
    <main className="container">
      <h1>DevSecOps Platform</h1>
      <p>Microservices Management Dashboard</p>

      <div className="version-banner">
        <span>●</span> Version 2.0 — CI/CD Deployment Successful
      </div>

      {message && <div className="message">{message}</div>}

      <section className="forms">
        <form onSubmit={createUser}>
          <h2>Create User</h2>

          <input
            placeholder="Username"
            required
            value={user.username}
            onChange={(e) =>
              setUser({ ...user, username: e.target.value })
            }
          />

          <input
            type="email"
            placeholder="Email"
            required
            value={user.email}
            onChange={(e) =>
              setUser({ ...user, email: e.target.value })
            }
          />

          <input
            type="password"
            placeholder="Password"
            required
            value={user.password}
            onChange={(e) =>
              setUser({ ...user, password: e.target.value })
            }
          />

          <button>Create User</button>
        </form>

        <form onSubmit={createProduct}>
          <h2>Create Product</h2>

          <input
            placeholder="Product name"
            required
            value={product.name}
            onChange={(e) =>
              setProduct({ ...product, name: e.target.value })
            }
          />

          <input
            placeholder="Description"
            value={product.description}
            onChange={(e) =>
              setProduct({ ...product, description: e.target.value })
            }
          />

          <input
            type="number"
            step="0.01"
            min="0.01"
            placeholder="Price"
            required
            value={product.price}
            onChange={(e) =>
              setProduct({ ...product, price: e.target.value })
            }
          />

          <input
            type="number"
            min="0"
            placeholder="Stock"
            required
            value={product.stock}
            onChange={(e) =>
              setProduct({ ...product, stock: e.target.value })
            }
          />

          <button>Create Product</button>
        </form>

        <form onSubmit={createOrder}>
          <h2>Create Order</h2>

          <input
            type="number"
            min="1"
            placeholder="User ID"
            required
            value={order.user_id}
            onChange={(e) =>
              setOrder({ ...order, user_id: e.target.value })
            }
          />

          <input
            type="number"
            min="1"
            placeholder="Product ID"
            required
            value={order.product_id}
            onChange={(e) =>
              setOrder({ ...order, product_id: e.target.value })
            }
          />

          <input
            type="number"
            min="1"
            placeholder="Quantity"
            required
            value={order.quantity}
            onChange={(e) =>
              setOrder({ ...order, quantity: e.target.value })
            }
          />

          <button>Create Order</button>
        </form>
      </section>
    </main>
  );
}

export default App;
