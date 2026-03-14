"""
E-Commerce Client - Test client for simulating order flow
"""

import grpc
import time

import sys
sys.path.append('../proto')
import user_pb2
import user_pb2_grpc
import product_pb2
import product_pb2_grpc
import order_pb2
import order_pb2_grpc


def main():
    """Simulate a complete e-commerce order flow"""

    print("=== E-Commerce Microservices Demo ===\n")

    # Connect to services
    print("1. Connecting to services...")
    user_channel = grpc.insecure_channel('localhost:50051')
    product_channel = grpc.insecure_channel('50052')
    order_channel = grpc.insecure_channel('localhost:50053')

    user_stub = user_pb2_grpc.UserServiceStub(user_channel)
    product_stub = product_pb2_grpc.ProductServiceStub(product_channel)
    order_stub = order_pb2_grpc.OrderServiceStub(order_channel)

    # Create a new user
    print("\n2. Creating new user...")
    user_response = user_stub.CreateUser(user_pb2.CreateUserRequest(
        name="Alice Johnson",
        email="alice@example.com"
    ))
    if user_response.success:
        user = user_response.user
        print(f"   User created: {user.name} (ID: {user.id})")
    else:
        print(f"   Failed: {user_response.message}")
        return

    # List all products
    print("\n3. Listing available products...")
    products_response = product_stub.ListProducts(product_pb2.ListProductsRequest())
    for product in products_response.products:
        print(f"   - {product.name}: ${product.price:.2f} (Stock: {product.stock})")

    # Create an order
    print("\n4. Creating order...")
    order_items = [
        order_pb2.OrderItem(product_id="prod-001", quantity=1, unit_price=0),
        order_pb2.OrderItem(product_id="prod-002", quantity=2, unit_price=0),
    ]

    order_response = order_stub.CreateOrder(order_pb2.CreateOrderRequest(
        user_id=user.id,
        items=order_items
    ))

    if order_response.success:
        order = order_response.order
        print(f"   Order created: {order.id}")
        print(f"   Total: ${order.total_amount:.2f}")
        print(f"   Status: {order.status}")
        print("   Items:")
        for item in order.items:
            print(f"      - {item.product_id}: {item.quantity}x @ ${item.unit_price:.2f}")
    else:
        print(f"   Failed: {order_response.message}")

    # Get the order
    print("\n5. Retrieving order...")
    get_response = order_stub.GetOrder(order_pb2.GetOrderRequest(
        id=order_response.order.id
    ))
    if get_response.success:
        o = get_response.order
        print(f"   Order {o.id}: {o.status}, ${o.total_amount:.2f}")

    # List all orders for user
    print("\n6. Listing user orders...")
    list_response = order_stub.ListOrders(order_pb2.ListOrdersRequest(
        user_id=user.id
    ))
    print(f"   User has {len(list_response.orders)} order(s)")

    print("\n=== Demo Complete ===")


if __name__ == '__main__':
    main()
