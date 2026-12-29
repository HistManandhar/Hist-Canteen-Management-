
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


# Student Table
class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String(255), nullable=False)

    orders = relationship(
        "Order",
        back_populates="student"
    )


# Food Items Table
class FoodItem(Base):
    __tablename__ = "food_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255))
    price = Column(Float, nullable=False)
    image = Column(String(255))
    available = Column(Integer, default=1)

    order_items = relationship(
        "OrderItem",
        back_populates="food"
    )


# Orders Table
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id")
    )

    total_price = Column(Float, nullable=False)

    status = Column(
        String(50),
        default="Pending"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    student = relationship(
        "Student",
        back_populates="orders"
    )

    order_items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )


# Order Items Table
class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )

    food_id = Column(
        Integer,
        ForeignKey("food_items.id", ondelete="SET NULL"),
        nullable=True
    )

    food_name = Column(String(100), nullable=False)

    quantity = Column(Integer, nullable=False, default=1)

    unit_price = Column(Float, nullable=False)

    order = relationship(
        "Order",
        back_populates="order_items"
    )

    food = relationship(
        "FoodItem",
        back_populates="order_items"
    )
