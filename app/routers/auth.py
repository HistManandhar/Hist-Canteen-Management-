
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pwdlib import PasswordHash

from app.database import SessionLocal
from app.models import Student

router = APIRouter()
templates = Jinja2Templates(directory="templates")

password_hash = PasswordHash.recommended()


# Registration page
@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )


# Process registration
@router.post("/register")
async def register_student(request: Request):
    form = await request.form()

    name = form.get("name")
    email = form.get("email")
    password = form.get("password")

    db = SessionLocal()

    try:
        existing_student = db.query(Student).filter(
            Student.email == email
        ).first()

        if existing_student:
            return templates.TemplateResponse(
                request=request,
                name="register.html",
                context={"error": "Email already registered!"}
            )

        hashed_password = password_hash.hash(password)

        new_student = Student(
            name=name,
            email=email,
            password=hashed_password
        )

        db.add(new_student)
        db.commit()

        return RedirectResponse(
            url="/login",
            status_code=303
        )

    finally:
        db.close()


# Login page
@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


# Process login
@router.post("/login")
async def login_student(request: Request):
    form = await request.form()

    email = form.get("email")
    password = form.get("password")

    db = SessionLocal()

    try:
        student = db.query(Student).filter(
            Student.email == email
        ).first()

        if not student or not password_hash.verify(
            password, student.password
        ):
            return templates.TemplateResponse(
                request=request,
                name="login.html",
                context={"error": "Incorrect email or password!"}
            )

        # Store student information in session
        request.session["student_id"] = student.id
        request.session["student_name"] = student.name

        # Redirect to dashboard
        return RedirectResponse(
            url="/dashboard",
            status_code=303
        )

    finally:
        db.close()


# Student dashboard
@router.get("/dashboard")
def dashboard(request: Request):

    student_id = request.session.get("student_id")

    if not student_id:
        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "student_name": request.session.get("student_name")
        }
    )
# Logout student
@router.get("/logout")
def logout_student(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=303
    )