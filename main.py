from fastapi import FastAPI
from fastapi import Request
from fastapi import Form

from fastapi.responses import RedirectResponse

from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from database import SessionLocal
from database import engine

from models import Base
from models import User
from models import Student

from auth import hash_password
from auth import verify
from auth import create_token


app = FastAPI()


Base.metadata.create_all(
    bind=engine
)


templates = Jinja2Templates(
    directory="templates"
)


app.mount(
    "/static",
    StaticFiles(
        directory="static"
    ),
    name="static"
)


@app.get("/")
def home(
    request: Request
):

    return templates.TemplateResponse(
        "home.html",
        {
            "request": request
        }
    )


@app.get("/register")
def register_page(
    request: Request
):

    return templates.TemplateResponse(
        "register.html",
        {
            "request": request
        }
    )


@app.post("/register")
def register_user(
    email: str = Form(...),
    password: str = Form(...)
):

    db = SessionLocal()

    user = User(
        email=email,
        password=hash_password(
            password
        )
    )

    db.add(user)

    db.commit()

    return RedirectResponse(
        "/login",
        status_code=303
    )


@app.get("/login")
def login_page(
    request: Request
):

    return templates.TemplateResponse(
        "login.html",
        {
            "request": request
        }
    )


@app.post("/login")
def login(
    email: str = Form(...),
    password: str = Form(...)
):

    db = SessionLocal()

    user = db.query(
        User
    ).filter(
        User.email == email
    ).first()

    if not user:

        return {
            "message": "User not found"
        }

    if not verify(
        password,
        user.password
    ):

        return {
            "message": "Wrong password"
        }

    token = create_token(
        {
            "email": email
        }
    )

    response = RedirectResponse(
        "/dashboard",
        status_code=303
    )

    response.set_cookie(
        key="token",
        value=token
    )

    return response


@app.get("/dashboard")
def dashboard(
    request: Request,
    search: str = ""
):

    db = SessionLocal()

    students = db.query(
        Student
    )

    if search:

        students = students.filter(
            Student.name.contains(search)
        )

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "students": students.all()
        }
    )


@app.post("/add")
def add_student(
    name: str = Form(...),
    age: int = Form(...),
    student_class: str = Form(...)
):

    db = SessionLocal()

    student = Student(
        name=name,
        age=age,
        student_class=student_class
    )

    db.add(student)

    db.commit()

    return RedirectResponse(
        "/dashboard",
        status_code=303
    )


@app.get("/delete/{student_id}")
def delete_student(
    student_id: int
):

    db = SessionLocal()

    student = db.query(
        Student
    ).filter(
        Student.id == student_id
    ).first()

    if student:

        db.delete(
            student
        )

        db.commit()

    return RedirectResponse(
        "/dashboard",
        status_code=303
    )