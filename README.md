# E-Commerce Microservices (gRPC)

gRPC-based microservices for e-commerce: User, Product, and Order services.

## Structure

```
ecommerce-grpc/
├── proto/
│   ├── user.proto           # User service definitions
│   ├── product.proto        # Product service definitions
│   └── order.proto          # Order service definitions
├── user-service/
│   └── server.py            # User service implementation
├── product-service/
│   └── server.py            # Product service implementation
├── order-service/
│   └── server.py            # Order service implementation
├── client/
│   └── client.py            # Demo client
└── README.md
```

## Requirements

```bash
pip install grpcio grpcio-tools
```

## Generate gRPC Code

```bash
# User service
python -m grpc_tools.protoc -I./proto --python_out=./user-service --grpc_python_out=./user-service ./proto/user.proto
python -m grpc_tools.protoc -I./proto --python_out=./product-service --grpc_python_out=./product-service ./proto/product.proto
python -m grpc_tools.protoc -I./proto --python_out=./order-service --grpc_python_out=./order-service ./proto/order.proto
python -m grpc_tools.protoc -I./proto --python_out=./client --grpc_python_out=./client ./proto/user.proto ./proto/product.proto ./proto/order.proto
```

## Usage

### Start services (in separate terminals)

```bash
# Terminal 1 - User Service
python user-service/server.py

# Terminal 2 - Product Service
python product-service/server.py

# Terminal 3 - Order Service (connects to User & Product)
python order-service/server.py

# Terminal 4 - Run demo client
python client/client.py
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| User | 50051 | Create and manage users |
| Product | 50052 | List and get products |
| Order | 50053 | Create and manage orders |

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Client    │────>│ Order Svc   │────>│  User Svc   │
│             │     │   :50053    │     │   :50051    │
│             │     └──────┬──────┘     └─────────────┘
│             │            │
│             │            v
│             │     ┌─────────────┐
│             └────>│ Product Svc │
│                   │   :50052    │
│                   └─────────────┘
```
