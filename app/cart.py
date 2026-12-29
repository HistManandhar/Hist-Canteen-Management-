
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.database import SessionLocal
from app.models import FoodItem


router = APIRouter()
templates = Jinja2Templates(directory="templates")


# ========================================
# 1. ADD FOOD TO CART
# ========================================

@router.post("/cart/add/{food_id}")
def add_to_cart(food_id: int, request: Request):

    if not request.session.get("student_id"):
        return RedirectResponse("/login", status_code=303)

    db = SessionLocal()

    try:
        food = db.query(FoodItem).filter(
            FoodItem.id == food_id,
            FoodItem.available == 1
        ).first()

        if not food:
            return RedirectResponse("/menu", status_code=303)

        cart = dict(request.session.get("cart", {}))

        food_key = str(food_id)
        cart[food_key] = int(cart.get(food_key, 0)) + 1

        request.session["cart"] = cart

        return RedirectResponse("/cart", status_code=303)

    finally:
        db.close()


# ========================================
# 2. VIEW SHOPPING CART
# ========================================

@router.get("/cart")
def view_cart(request: Request):

    if not request.session.get("student_id"):
        return RedirectResponse("/login", status_code=303)

    cart = request.session.get("cart", {})
    db = SessionLocal()

    try:
        cart_items = []
        total_price = 0

        for food_id, quantity in cart.items():

            food = db.query(FoodItem).filter(
                FoodItem.id == int(food_id),
                FoodItem.available == 1
            ).first()

            if food:
                subtotal = food.price * quantity

                cart_items.append({
                    "id": food.id,
                    "name": food.name,
                    "price": food.price,
                    "image": food.image,
                    "quantity": quantity,
                    "subtotal": subtotal
                })

                total_price += subtotal

        return templates.TemplateResponse(
            request=request,
            name="cart.html",
            context={
                "cart_items": cart_items,
                "total_price": total_price
            }
        )

    finally:
        db.close()


# ========================================
# 3. UPDATE CART QUANTITY
# ========================================

@router.post("/cart/update/{food_id}")
async def update_cart_quantity(food_id: int, request: Request):

    if not request.session.get("student_id"):
        return RedirectResponse("/login", status_code=303)

    form = await request.form()
    action = form.get("action")

    cart = dict(request.session.get("cart", {}))
    food_key = str(food_id)

    if food_key in cart:

        if action == "increase":
            cart[food_key] = int(cart[food_key]) + 1

        elif action == "decrease":
            cart[food_key] = int(cart[food_key]) - 1

            if cart[food_key] <= 0:
                del cart[food_key]

    request.session["cart"] = cart

    return RedirectResponse("/cart", status_code=303)
# 4. Remove Item from Cart
@router.post("/cart/remove/{food_id}")
def remove_from_cart(food_id: int, request: Request):

    if not request.session.get("student_id"):
        return RedirectResponse("/login", status_code=303)


    cart = dict(request.session.get("cart", {}))

    food_key = str(food_id)

    if food_key in cart:
        del cart[food_key]

    request.session["cart"] = cart

    return RedirectResponse(
    url=f"/orders/confirmation/{new_order.id}",
    status_code=303
)
