from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import psycopg2
import os

load_dotenv()

app = FastAPI()

# -------------------- CORS --------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- Database Connection --------------------

def get_connection():
    return psycopg2.connect(
        os.getenv("DATABASE_URL"),
        sslmode="require"
    )

# -------------------- Student Model --------------------

class Student(BaseModel):
    id: int | None = None
    name: str | None = None
    course: str | None = None

# ===========================================================
# GET ALL STUDENTS
# ===========================================================

@app.get("/students")
def get_students():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    result = []

    for row in rows:
        result.append({
            "id": row[0],
            "name": row[1],
            "course": row[2]
        })

    return result

# ===========================================================
# GET SINGLE STUDENT
# ===========================================================

@app.get("/students/{id}")
def get_single_student(id: int):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    row = cursor.fetchone()

    cursor.close()
    connection.close()

    if row:
        return {
            "id": row[0],
            "name": row[1],
            "course": row[2]
        }

    return {
        "message": "Student Not Found"
    }

# ===========================================================
# CREATE STUDENT
# ===========================================================

@app.post("/students")
def create_student_record(student: Student):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO students(id,name,course) VALUES(%s,%s,%s)",
        (student.id, student.name, student.course)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student Record Created Successfully"
    }

# ===========================================================
# REPLACE STUDENT (PUT)
# ===========================================================

@app.put("/students/{id}")
def replace_student_record(id: int, student: Student):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE students
        SET id=%s,
            name=%s,
            course=%s
        WHERE id=%s
        """,
        (student.id, student.name, student.course, id)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student Record Replaced Successfully"
    }

# ===========================================================
# UPDATE STUDENT (PATCH)
# ===========================================================

@app.patch("/students/{id}")
def update_student_record(id: int, student: Student):

    connection = get_connection()
    cursor = connection.cursor()

    if student.id is not None:
        cursor.execute(
            "UPDATE students SET id=%s WHERE id=%s",
            (student.id, id)
        )

    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name=%s WHERE id=%s",
            (student.name, id)
        )

    if student.course is not None:
        cursor.execute(
            "UPDATE students SET course=%s WHERE id=%s",
            (student.course, id)
        )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student Record Updated Successfully"
    }

# ===========================================================
# DELETE STUDENT
# ===========================================================

@app.delete("/students/{id}")
def delete_student_record(id: int):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student Record Deleted Successfully"
    }

# ===========================================================
# HOME ROUTE
# ===========================================================

@app.get("/")
def home():
    return {
        "message": "Student Management System API is Running Successfully"
    }