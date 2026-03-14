"""
Product Service - gRPC microservice for product catalog
"""

import grpc
import uuid
from concurrent import futures
from typing import Dict

import sys
sys.path.append('../proto')
import product_pb2
import product_pb2_grpc


class ProductStore:
    """In-memory product storage"""

    def __init__(self):
        self.products: Dict[str, product_pb2.Product] = {}
        self._init_sample_products()

    def _init_sample_products(self):
        """Initialize with sample products"""
        samples = [
            ("Laptop", "High-performance laptop", 999.99, 50),
            ("Smartphone", "Latest smartphone", 699.99, 100),
            ("Headphones", "Wireless headphones", 149.99, 200),
            ("Tablet", "10-inch tablet", 399.99, 75),
            ("Smartwatch", "Fitness smartwatch", 249.99, 150),
        ]
        for i, (name, desc, price, stock) in enumerate(samples, 1):
            product_id = f"prod-{i:03d}"
            self.products[product_id] = product_pb2.Product(
                id=product_id,
                name=name,
                description=desc,
                price=price,
                stock=stock
            )

    def get_product(self, product_id: str) -> product_pb2.Product:
        """Get product by ID"""
        return self.products.get(product_id)

    def list_products(self) -> list:
        """List all products"""
        return list(self.products.values())


class ProductService(product_pb2_grpc.ProductServiceServicer):
    """gRPC Product Service implementation"""

    def __init__(self):
        self.store = ProductStore()

    def GetProduct(self, request: product_pb2.GetProductRequest,
                   context: grpc.ServicerContext) -> product_pb2.ProductResponse:
        """Get product by ID"""
        product = self.store.get_product(request.id)
        if product:
            return product_pb2.ProductResponse(
                product=product,
                success=True,
                message="Product found"
            )
        return product_pb2.ProductResponse(
            success=False,
            message="Product not found"
        )

    def ListProducts(self, request: product_pb2.ListProductsRequest,
                     context: grpc.ServicerContext) -> product_pb2.ListProductsResponse:
        """List all products"""
        products = self.store.list_products()
        return product_pb2.ListProductsResponse(products=products)


def serve(port: int = 50052):
    """Start the Product Service"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    product_pb2_grpc.add_ProductServiceServicer_to_server(ProductService(), server)
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    print(f"Product Service started on port {port}")
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
