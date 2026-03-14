"""
Order Service - gRPC microservice for order management
Communicates with User Service and Product Service via gRPC
"""

import grpc
import uuid
import time
from concurrent import futures
from datetime import datetime
from typing import Dict, Optional

import sys
sys.path.append('../proto')
import order_pb2
import order_pb2_grpc
import user_pb2
import product_pb2


class OrderStore:
    """In-memory order storage"""

    def __init__(self):
        self.orders: Dict[str, order_pb2.Order] = {}

    def create_order(self, user_id: str, items: list) -> order_pb2.Order:
        """Create a new order"""
        order_id = f"ord-{uuid.uuid4().hex[:8]}"
        now = datetime.now().isoformat()

        order_items = []
        total_amount = 0.0

        for item in items:
            order_item = order_pb2.OrderItem(
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.unit_price
            )
            order_items.append(order_item)
            total_amount += item.quantity * item.unit_price

        order = order_pb2.Order(
            id=order_id,
            user_id=user_id,
            items=order_items,
            total_amount=total_amount,
            status="pending",
            created_at=now
        )
        self.orders[order_id] = order
        return order

    def get_order(self, order_id: str) -> Optional[order_pb2.Order]:
        """Get order by ID"""
        return self.orders.get(order_id)

    def list_orders(self, user_id: str = None) -> list:
        """List orders, optionally filtered by user"""
        orders = list(self.orders.values())
        if user_id:
            orders = [o for o in orders if o.user_id == user_id]
        return orders


class OrderService(order_pb2_grpc.OrderServiceServicer):
    """gRPC Order Service implementation"""

    def __init__(self, user_channel: grpc.Channel, product_channel: grpc.Channel):
        # Connect to other services
        self.user_stub = user_pb2_grpc.UserServiceStub(user_channel)
        self.product_stub = product_pb2_grpc.ProductServiceStub(product_channel)
        self.store = OrderStore()

    def _validate_user(self, user_id: str) -> bool:
        """Validate user exists via User Service"""
        try:
            response = self.user_stub.GetUser(user_pb2.GetUserRequest(id=user_id))
            return response.success
        except grpc.RpcError:
            return False

    def _get_product_price(self, product_id: str) -> float:
        """Get product price from Product Service"""
        try:
            response = self.product_stub.GetProduct(product_pb2.GetProductRequest(id=product_id))
            if response.success:
                return response.product.price
        except grpc.RpcError:
            pass
        return 0.0

    def CreateOrder(self, request: order_pb2.CreateOrderRequest,
                    context: grpc.ServicerContext) -> order_pb2.OrderResponse:
        """Create a new order"""
        try:
            # Validate user
            if not self._validate_user(request.user_id):
                return order_pb2.OrderResponse(
                    success=False,
                    message="User not found"
                )

            # Enrich items with prices from Product Service
            enriched_items = []
            for item in request.items:
                unit_price = self._get_product_price(item.product_id)
                enriched_items.append(order_pb2.OrderItem(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    unit_price=unit_price
                ))

            # Create order
            order = self.store.create_order(request.user_id, enriched_items)

            # Update status to confirmed
            order.status = "confirmed"

            return order_pb2.OrderResponse(
                order=order,
                success=True,
                message="Order created successfully"
            )
        except Exception as e:
            return order_pb2.OrderResponse(
                success=False,
                message=f"Error: {str(e)}"
            )

    def GetOrder(self, request: order_pb2.GetOrderRequest,
                 context: grpc.ServicerContext) -> order_pb2.OrderResponse:
        """Get order by ID"""
        order = self.store.get_order(request.id)
        if order:
            return order_pb2.OrderResponse(
                order=order,
                success=True,
                message="Order found"
            )
        return order_pb2.OrderResponse(
            success=False,
            message="Order not found"
        )

    def ListOrders(self, request: order_pb2.ListOrdersRequest,
                   context: grpc.ServicerContext) -> order_pb2.ListOrdersResponse:
        """List orders"""
        orders = self.store.list_orders(request.user_id if request.user_id else None)
        return order_pb2.ListOrdersResponse(orders=orders)


def serve(port: int = 50053):
    """Start the Order Service"""
    # Connect to User and Product services
    user_channel = grpc.insecure_channel('localhost:50051')
    product_channel = grpc.insecure_channel('localhost:50052')

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    order_pb2_grpc.add_OrderServiceServicer_to_server(
        OrderService(user_channel, product_channel), server
    )
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    print(f"Order Service started on port {port}")
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
