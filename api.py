from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os

STUDENTS_FILE = "students.txt"
COURSES_FILE = "courses.txt"
ENROLLMENTS_FILE = "enrollments.txt"

def load_data(filename):
    data = []
    if not os.path.exists(filename):
        return data
    
    with open(filename, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
                
            if filename == STUDENTS_FILE:
                parts = line.split("|")
                if len(parts) >= 3:
                    data.append({
                        "id": int(parts[0]),
                        "name": parts[1],
                        "age": int(parts[2])
                    })
            elif filename == COURSES_FILE:
                parts = line.split("|")
                if len(parts) >= 3:
                    data.append({
                        "id": int(parts[0]),
                        "title": parts[1],
                        "code": parts[2]
                    })
            elif filename == ENROLLMENTS_FILE:
                parts = line.split("|")
                if len(parts) >= 3:
                    data.append({
                        "id": int(parts[0]),
                        "student_id": int(parts[1]),
                        "course_id": int(parts[2])
                    })
    return data

def save_data(filename, data):
    with open(filename, "w") as f:
        for item in data:
            if filename == STUDENTS_FILE:
                line = f"{item['id']}|{item['name']}|{item['age']}\n"
            elif filename == COURSES_FILE:
                line = f"{item['id']}|{item['title']}|{item['code']}\n"
            elif filename == ENROLLMENTS_FILE:
                line = f"{item['id']}|{item['student_id']}|{item['course_id']}\n"
            f.write(line)

def get_next_id(data):
    if not data:
        return 1
    return max(item["id"] for item in data) + 1


class Student(BaseModel):
    name: str
    age: int

class Course(BaseModel):
    title: str
    code: str

class Enroll(BaseModel):
    student_id: int
    course_id: int

app = FastAPI()

@app.post("/students/add")
def add_student(student: Student):
    students = load_data(STUDENTS_FILE)
    student_id = get_next_id(students)
    students.append({"id": student_id, "name": student.name, "age": student.age})
    save_data(STUDENTS_FILE, students)
    return {"message": "Student added", "id": student_id}


@app.get("/students")
def get_students():
    return load_data(STUDENTS_FILE)


@app.get("/students/{student_id}")
def get_student(student_id: int):
    students = load_data(STUDENTS_FILE)
    for s in students:
        if s["id"] == student_id:
            return s
    raise HTTPException(status_code=404, detail="Student not found")


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    students = load_data(STUDENTS_FILE)
    students = [s for s in students if s["id"] != student_id]
    save_data(STUDENTS_FILE, students)
    return {"message": "Student deleted"}

@app.post("/courses/add")
def add_course(course: Course):
    courses = load_data(COURSES_FILE)
    course_id = get_next_id(courses)
    courses.append({"id": course_id, "title": course.title, "code": course.code})
    save_data(COURSES_FILE, courses)
    return {"message": "Course added", "id": course_id}


@app.get("/courses")
def get_courses():
    return load_data(COURSES_FILE)


@app.get("/courses/{course_id}")
def get_course(course_id: int):
    courses = load_data(COURSES_FILE)
    for c in courses:
        if c["id"] == course_id:
            return c
    raise HTTPException(status_code=404, detail="Course not found")


@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    courses = load_data(COURSES_FILE)
    courses = [c for c in courses if c["id"] != course_id]
    save_data(COURSES_FILE, courses)
    return {"message": "Course deleted"}

@app.post("/enroll/add")
def enroll_student(e: Enroll):
    enrollments = load_data(ENROLLMENTS_FILE)
    enroll_id = get_next_id(enrollments)

    enrollments.append({
        "id": enroll_id,
        "student_id": e.student_id,
        "course_id": e.course_id
    })

    save_data(ENROLLMENTS_FILE, enrollments)
    return {"message": "Enrollment added", "id": enroll_id}


@app.get("/enroll")
def list_enrollments():
    return load_data(ENROLLMENTS_FILE)

@app.delete("/enroll/{enroll_id}")
def delete_enrollment(enroll_id: int):
    enrollments = load_data(ENROLLMENTS_FILE)
    enrollments = [e for e in enrollments if e["id"] != enroll_id]
    save_data(ENROLLMENTS_FILE, enrollments)
    return {"message": "Enrollment deleted"}

@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    students = load_data(STUDENTS_FILE)
    updated = False
    
    for s in students:
        if s["id"] == student_id:
            s["name"] = student.name
            s["age"] = student.age
            updated = True
            break
    
    if updated:
        save_data(STUDENTS_FILE, students)
        return {"message": "Student updated successfully"}
    else:
        raise HTTPException(status_code=404, detail="Student not found")



# Update endpoints for Courses and Enrollments
@app.put("/courses/{course_id}")
def update_course(course_id: int, course: Course):
    courses = load_data(COURSES_FILE)
    updated = False
    
    for c in courses:
        if c["id"] == course_id:
            c["title"] = course.title
            c["code"] = course.code
            updated = True
            break
    
    if updated:
        save_data(COURSES_FILE, courses)
        return {"message": "Course updated successfully"}
    else:
        raise HTTPException(status_code=404, detail="Course not found")

@app.put("/enroll/{enroll_id}")
def update_enrollment(enroll_id: int, enrollment: Enroll):
    enrollments = load_data(ENROLLMENTS_FILE)
    updated = False
    
    for e in enrollments:
        if e["id"] == enroll_id:
            e["student_id"] = enrollment.student_id
            e["course_id"] = enrollment.course_id
            updated = True
            break
    
    if updated:
        save_data(ENROLLMENTS_FILE, enrollments)
        return {"message": "Enrollment updated successfully"}
    else:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    
import threading
import socket

DISCOVERY_PORT = 9999
API_PORT = 8000

def discovery_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("", DISCOVERY_PORT))
    print(f"[DISCOVERY] Listening on UDP port {DISCOVERY_PORT}")

    while True:
        data, addr = s.recvfrom(1024)
        message = data.decode()

        if message == "FIND_API_SERVER":
            server_ip = socket.gethostbyname(socket.gethostname())
            reply = f"{server_ip}:{API_PORT}"
            s.sendto(reply.encode(), addr)

def start_discovery_thread():
    thread = threading.Thread(target=discovery_server, daemon=True)
    thread.start()


start_discovery_thread()