from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.product import Product
from app.models.order import Order
from app.schemas.order import OrderCreate, OrderOut
from app.dependencies import get_current_user

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
async def create_order(
    order: OrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Product).filter(Product.id == order.product_id).with_for_update()
    )
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    if product.stock < order.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Not enough stock. Available: {product.stock}",
        )

    total_price = product.price * order.quantity

    new_order = Order(
        buyer_id=current_user.id,
        product_id=product.id,
        quantity=order.quantity,
        total_price=total_price,
    )

    product.stock -= order.quantity

    db.add(new_order)
    await db.commit()
    await db.refresh(new_order)

    return new_order


@router.get("/me", response_model=List[OrderOut])
async def list_my_orders(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Order).filter(Order.buyer_id == current_user.id))
    return result.scalars().all()