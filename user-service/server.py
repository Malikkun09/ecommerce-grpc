"""
User Service - gRPC microservice for user management
"""

import grpc
import time
import uuid
from concurrent import futures
from datetime import datetime
from typing import Dict

import sys
sys.path.append('../proto')
import user_pb2
import user_pb2_grpc


class UserStore:
    """In-memory user storage"""

    def __init__(self):
        self.users: Dict[str, user_pb2.User] = {}

    def create_user(self, name: str, email: str) -> user_pb2.User:
        """Create a new user"""
        user_id = str(uuid.uuid4())[:8]
        now = datetime.now().isoformat()
        user = user_pb2.User(
            id=user_id,
            name=name,
            email=email,
            created_at=now
        )
        self.users[user_id] = user
        return user

    def get_user(self, user_id: str) -> user_pb2.User:
        """Get user by ID"""
        return self.users.get(user_id)

    def list_users(self) -> list:
        """List all users"""
        return list(self.users.values())


class UserService(user_pb2_grpc.UserServiceServicer):
    """gRPC User Service implementation"""

    def __init__(self):
        self.store = UserStore()
        # Add sample users
        self.store.create_user("John Doe", "john@example.com")
        self.store.create_user("Jane Smith", "jane@example.com")

    def CreateUser(self, request: user_pb2.CreateUserRequest,
                   context: grpc.ServicerContext) -> user_pb2.UserResponse:
        """Create a new user"""
        try:
            user = self.store.create_user(request.name, request.email)
            return user_pb2.UserResponse(
                user=user,
                success=True,
                message="User created successfully"
            )
        except Exception as e:
            return user_pb2.UserResponse(
                success=False,
                message=f"Error: {str(e)}"
            )

    def GetUser(self, request: user_pb2.GetUserRequest,
                context: grpc.ServicerContext) -> user_pb2.UserResponse:
        """Get user by ID"""
        user = self.store.get_user(request.id)
        if user:
            return user_pb2.UserResponse(
                user=user,
                success=True,
                message="User found"
            )
        return user_pb2.UserResponse(
            success=False,
            message="User not found"
        )

    def ListUsers(self, request: user_pb2.ListUsersRequest,
                  context: grpc.ServicerContext) -> user_pb2.ListUsersResponse:
        """List all users"""
        users = self.store.list_users()
        return user_pb2.ListUsersResponse(users=users)


def serve(port: int = 50051):
    """Start the User Service"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(UserService(), server)
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    print(f"User Service started on port {port}")
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
