
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.database import SessionLocal
from app.models import FoodItem, Order, OrderItem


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
                quantity = int(quantity)

                if quantity <= 0:
                    continue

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


# ========================================
# 4. REMOVE ITEM FROM CART
# ========================================

@router.post("/cart/remove/{food_id}")
def remove_from_cart(food_id: int, request: Request):

    if not request.session.get("student_id"):
        return RedirectResponse("/login", status_code=303)

    cart = dict(request.session.get("cart", {}))

    food_key = str(food_id)

    if food_key in cart:
        del cart[food_key]

    request.session["cart"] = cart

    return RedirectResponse("/cart", status_code=303)


# ========================================
# 5. PLACE ORDER
# ========================================

@router.post("/cart/place-order")
def place_order(request: Request):

    student_id = request.session.get("student_id")

    if not student_id:
        return RedirectResponse("/login", status_code=303)

    cart = dict(request.session.get("cart", {}))

    if not cart:
        return RedirectResponse("/cart", status_code=303)

    db = SessionLocal()

    try:

        total_price = 0
        order_items = []
        invalid_items = []

        # Validate food items
        for food_id, quantity in cart.items():

            quantity = int(quantity)

            food = db.query(FoodItem).filter(
                FoodItem.id == int(food_id),
                FoodItem.available == 1
            ).first()

            if not food or quantity <= 0:
                invalid_items.append(food_id)
                continue

            subtotal = food.price * quantity
            total_price += subtotal

            order_items.append({
                "food_id": food.id,
                "food_name": food.name,
                "quantity": quantity,
                "unit_price": food.price
            })

        # Remove invalid items from cart
        if invalid_items:

            for food_id in invalid_items:
                cart.pop(food_id, None)

            request.session["cart"] = cart

            print("Removed unavailable food items:", invalid_items)

            return RedirectResponse("/cart", status_code=303)

        # Check whether any valid items remain
        if not order_items:
            return RedirectResponse("/cart", status_code=303)

        # Create new order
        new_order = Order(
            student_id=student_id,
            total_price=total_price,
            status="Pending"
        )

        db.add(new_order)
        db.flush()

        # Save order items
        for item in order_items:

            new_order_item = OrderItem(
                order_id=new_order.id,
                food_id=item["food_id"],
                food_name=item["food_name"],
                quantity=item["quantity"],
                unit_price=item["unit_price"]
            )

            db.add(new_order_item)

        # Save everything to database
        db.commit()

        order_id = new_order.id

        print("ORDER SUCCESSFULLY CREATED")
        print("ORDER ID:", order_id)
        print("STUDENT ID:", student_id)
        print("TOTAL PRICE:", total_price)

        # Clear cart after successful order
        request.session["cart"] = {}

        return RedirectResponse(
            url=f"/orders/confirmation/{order_id}",
            status_code=303
        )

    except Exception as e:

        db.rollback()

        print("ORDER CREATION ERROR:", str(e))

        raise

    finally:
        db.close()
