from fastapi import *
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from database import Base
from database import engine
from auth import *

app=FastAPI()

Base.metadata.create_all(
bind=engine
)

templates=Jinja2Templates(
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
request:Request
):

    return templates.TemplateResponse(
        "home.html",
        {
            "request":request
        }
    )


@app.get("/login")
def login_page(
request:Request
):

    return templates.TemplateResponse(
        "login.html",
        {
            "request":request
        }
    )


@app.get("/register")
def register(
request:Request
):

    return templates.TemplateResponse(
        "register.html",
        {
            "request":request
        }
    )


@app.post("/register")
def register_user(
email:str=Form(...),
password:str=Form(...)
):

    db=SessionLocal()

    user=User(
        email=email,
        password=hash_password(
            password
        )
    )

    db.add(user)

    db.commit()

    return RedirectResponse(
        "/login",
        303
    )


@app.post("/login")
def login(
email:str=Form(...),
password:str=Form(...)
):

    db=SessionLocal()

    user=db.query(User).filter(
        User.email==email
    ).first()

    if user and verify(
        password,
        user.password
    ):

        token=create_token(
            {
                "email":email
            }
        )

        response=RedirectResponse(
            "/dashboard",
            303
        )

        response.set_cookie(
            "token",
            token
        )

        return response

    return {
        "message":"invalid"
    }


@app.get("/dashboard")
def dashboard(
request:Request,
search:str=""
):

    db=SessionLocal()

    students=db.query(
        Student
    )

    if search:

        students=students.filter(
            Student.name.contains(search)
        )

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request":request,
            "students":students.all()
        }
    )


@app.post("/add")
def add(
name:str=Form(...),
age:int=Form(...),
student_class:str=Form(...)
):

    db=SessionLocal()

    db.add(
        Student(
            name=name,
            age=age,
            student_class=student_class
        )
    )

    db.commit()

    return RedirectResponse(
        "/dashboard",
        303
    )


@app.get("/delete/{id}")
def delete(id:int):

    db=SessionLocal()

    s=db.query(Student).get(id)

    db.delete(s)

    db.commit()

    return RedirectResponse(
        "/dashboard",
        303
    )