import socket
import requests

DISCOVERY_PORT = 9999

def find_api_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(3)

    message = "FIND_API_SERVER".encode()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.sendto(message, ('<broadcast>', DISCOVERY_PORT))

    try:
        data, server = s.recvfrom(1024)
        reply = data.decode()
        print(f"[INFO] API Server found at {reply}")
        return "http://" + reply
    except socket.timeout:
        print("[ERROR] API server not found on LAN!")
        return None


API = find_api_server()
if API is None:
    exit()


def add_student(name, age):
    r = requests.post(API + "/students/add", json={"name": name, "age": age})
    return r.json()

def list_students():
    return requests.get(API + "/students").json()

def get_student(student_id):
    r = requests.get(API + f"/students/{student_id}")
    return r.json() if r.status_code == 200 else None

def delete_student(student_id):
    r = requests.delete(API + f"/students/{student_id}")
    return r.status_code == 200


def add_course(title, code):
    r = requests.post(API + "/courses/add", json={"title": title, "code": code})
    return r.json()

def list_courses():
    return requests.get(API + "/courses").json()

def get_course(course_id):
    r = requests.get(API + f"/courses/{course_id}")
    return r.json() if r.status_code == 200 else None

def delete_course(course_id):
    r = requests.delete(API + f"/courses/{course_id}")
    return r.status_code == 200


def enroll_student(student_id, course_id):
    r = requests.post(API + "/enroll/add",
                      json={"student_id": student_id, "course_id": course_id})
    return r.json()

def list_enrollments():
    return requests.get(API + "/enroll").json()

def delete_enrollment(enroll_id):
    r = requests.delete(API + f"/enroll/{enroll_id}")
    return r.status_code == 200

def update_student(student_id, name, age):
    r = requests.put(API + f"/students/{student_id}", json={"name": name, "age": age})
    return r.json() if r.status_code == 200 else None

def update_course(course_id, title, code):
    r = requests.put(API + f"/courses/{course_id}", json={"title": title, "code": code})
    return r.json() if r.status_code == 200 else None

def update_enrollment(enroll_id, student_id, course_id):
    r = requests.put(API + f"/enroll/{enroll_id}", 
                     json={"student_id": student_id, "course_id": course_id})
    return r.json() if r.status_code == 200 else None


def _input_int(prompt):
    while True:
        v = input(prompt).strip()
        if v.isdigit():
            return int(v)
        print("Invalid input. Enter a number.")


def student_menu():
    while True:
        print()
        print("===== Students Menu =====")
        print("1. Add student")
        print("2. List students")
        print("3. Get student")
        print("4. Update student")
        print("5. Delete student")
        print("0. Back")
        choice = input("Choose: ").strip()

        if choice == "1":
            name = input("Name: ").strip()
            age = _input_int("Age: ")
            result = add_student(name, age)
            print(result)

        elif choice == "2":
            for s in list_students():
                print(s)

        elif choice == "3":
            sid = _input_int("Student id: ")
            s = get_student(sid)
            print(s if s else "Not found")

        elif choice == "4":  # NEW UPDATE OPTION
            sid = _input_int("Student id to update: ")
            name = input("New name: ").strip()
            age = _input_int("New age: ")
            result = update_student(sid, name, age)
            print(result if result else "Update failed - student not found")

        elif choice == "5":  # Changed from "4" to "5"
            sid = _input_int("Student id: ")
            ok = delete_student(sid)
            print("Deleted" if ok else "Not found")

        elif choice == "0":
            break

        else:
            print("Invalid option")

def course_menu():
    while True:
        print()
        print("===== Courses Menu =====")
        print("1. Add course")
        print("2. List courses")
        print("3. Get course")
        print("4. Update course")
        print("5. Delete course")
        print("0. Back")
        choice = input("Choose: ").strip()

        if choice == "1":
            title = input("Course Title: ").strip()
            code = input("Course Code: ").strip()
            result = add_course(title, code)
            print(result)

        elif choice == "2":
            for c in list_courses():
                print(c)

        elif choice == "3":
            cid = _input_int("Course id: ")
            c = get_course(cid)
            print(c if c else "Not found")

        elif choice == "4":  # NEW UPDATE OPTION
            cid = _input_int("Course id to update: ")
            title = input("New title: ").strip()
            code = input("New code: ").strip()
            result = update_course(cid, title, code)
            print(result if result else "Update failed - course not found")

        elif choice == "5":  # Changed from "4" to "5"
            cid = _input_int("Course id: ")
            ok = delete_course(cid)
            print("Deleted" if ok else "Not found")

        elif choice == "0":
            break

        else:
            print("Invalid option")


def enrollment_menu():
    while True:
        print()
        print("===== Enrollment Menu =====")
        print("1. Enroll student")
        print("2. List all enrollments")
        print("3. Update enrollment")
        print("4. Delete enrollment")
        print("0. Back")
        choice = input("Choose: ").strip()

        if choice == "1":
            sid = _input_int("Student id: ")
            cid = _input_int("Course id: ")
            result = enroll_student(sid, cid)
            print(result)

        elif choice == "2":
            for e in list_enrollments():
                print(e)

        elif choice == "3":  # NEW UPDATE OPTION
            eid = _input_int("Enrollment id to update: ")
            sid = _input_int("New student id: ")
            cid = _input_int("New course id: ")
            result = update_enrollment(eid, sid, cid)
            print(result if result else "Update failed - enrollment not found")

        elif choice == "4":  # Changed from "2" to "4"
            eid = _input_int("Enrollment id: ")
            ok = delete_enrollment(eid)
            print("Deleted" if ok else "Not found")

        elif choice == "0":
            break

        else:
            print("Invalid option")


def main_menu():
    while True:
        print()
        print("========= Main Menu =========")
        print("1. Students")
        print("2. Courses")
        print("3. Enrollments")
        print("0. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            student_menu()
        elif choice == "2":
            course_menu()
        elif choice == "3":
            enrollment_menu()
        elif choice == "0":
            print("Exit")
            break
        else:
            print("Invalid option")


if __name__ == "__main__":
    main_menu()