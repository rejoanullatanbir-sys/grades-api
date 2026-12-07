# main.py
# My FastAPI app with all the routes.
# To run:  fastapi dev main.py
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import Student, Course, Grade
from schemas import (
    StudentCreate, StudentUpdate, StudentOut,
    CourseCreate, CourseUpdate, CourseOut,
    GradeCreate, GradeUpdate, GradeOut,
    StudentAverage, CourseAverage,
)

app = FastAPI()

# STUDENTS
# create a new student
@app.post("/students", response_model=StudentOut, status_code=201)
def create_student(student_data: StudentCreate, db: Session = Depends(get_db)):
    # check if the email is already used
    old_student = db.query(Student).filter(Student.email == student_data.email).first()
    if old_student:
        raise HTTPException(status_code=409, detail="Email already exists")

    new_student = Student(
        full_name=student_data.full_name,
        email=student_data.email,
        birth_date=student_data.birth_date,
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student
# get all students (with skip, limit and name search)
@app.get("/students", response_model=list[StudentOut])
def get_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    name: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Student)

    # if a name is given, search for it (not case sensitive)
    if name:
        query = query.filter(Student.full_name.ilike(f"%{name}%"))

    students = query.order_by(Student.student_id).offset(skip).limit(limit).all()
    return students
# get one student
@app.get("/students/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.student_id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student
# update a student
@app.patch("/students/{student_id}", response_model=StudentOut)
def update_student(student_id: int, student_data: StudentUpdate, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.student_id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    # only take the fields the user sent
    update_data = student_data.model_dump(exclude_unset=True)

    # if the email is changing, check no other student has it
    if "email" in update_data and update_data["email"] != student.email:
        other_student = (
            db.query(Student)
            .filter(Student.email == update_data["email"], Student.student_id != student_id)
            .first()
        )
        if other_student:
            raise HTTPException(status_code=409, detail="Email already exists")

    for key, value in update_data.items():
        # full_name and email can not be empty in the database, so skip None
        if value is None and key != "birth_date":
            continue
        setattr(student, key, value)

    db.commit()
    db.refresh(student)
    return student
# delete a student and all their grades
@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.student_id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    # first delete the grades, then the student
    db.query(Grade).filter(Grade.student_id == student_id).delete()
    db.delete(student)
    db.commit()  # both deletes happen together
    return None
# COURSES
# create a new course
@app.post("/courses", response_model=CourseOut, status_code=201)
def create_course(course_data: CourseCreate, db: Session = Depends(get_db)):
    new_course = Course(
        course_name=course_data.course_name,
        instructor_name=course_data.instructor_name,
        credits=course_data.credits,
    )
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course
# get all courses
@app.get("/courses", response_model=list[CourseOut])
def get_courses(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    courses = db.query(Course).order_by(Course.course_id).offset(skip).limit(limit).all()
    return courses
# get one course
@app.get("/courses/{course_id}", response_model=CourseOut)
def get_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.course_id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course
# update a course
@app.patch("/courses/{course_id}", response_model=CourseOut)
def update_course(course_id: int, course_data: CourseUpdate, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.course_id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    update_data = course_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        # no course column can be empty, so skip None
        if value is None:
            continue
        setattr(course, key, value)

    db.commit()
    db.refresh(course)
    return course
# delete a course (only if it has no grades)
@app.delete("/courses/{course_id}", status_code=204)
def delete_course(course_id: int, db: Session = Depends(get_db)):
    course = db.query(Course).filter(Course.course_id == course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    # if the course still has grades, we do not delete it
    grade = db.query(Grade).filter(Grade.course_id == course_id).first()
    if grade:
        raise HTTPException(status_code=409, detail="Course has grades; delete them first")

    db.delete(course)
    db.commit()
    return None
# GRADES
# add a new grade
@app.post("/grades", response_model=GradeOut, status_code=201)
def create_grade(grade_data: GradeCreate, db: Session = Depends(get_db)):
    # check the student exists (400 because the bad id is in the body)
    student = db.query(Student).filter(Student.student_id == grade_data.student_id).first()
    if student is None:
        raise HTTPException(status_code=400, detail="Unknown student_id")

    # check the course exists
    course = db.query(Course).filter(Course.course_id == grade_data.course_id).first()
    if course is None:
        raise HTTPException(status_code=400, detail="Unknown course_id")

    # a student can have only one grade in a course
    old_grade = (
        db.query(Grade)
        .filter(Grade.student_id == grade_data.student_id, Grade.course_id == grade_data.course_id)
        .first()
    )
    if old_grade:
        raise HTTPException(status_code=409, detail="This student already has a grade in this course")

    new_grade = Grade(
        student_id=grade_data.student_id,
        course_id=grade_data.course_id,
        grade=grade_data.grade,
    )
    db.add(new_grade)
    db.commit()
    db.refresh(new_grade)
    return new_grade
# get all grades of one student
@app.get("/students/{student_id}/grades", response_model=list[GradeOut])
def get_student_grades(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.student_id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    grades = db.query(Grade).filter(Grade.student_id == student_id).order_by(Grade.grade_id).all()
    return grades
# change a grade
@app.patch("/grades/{grade_id}", response_model=GradeOut)
def update_grade(grade_id: int, grade_data: GradeUpdate, db: Session = Depends(get_db)):
    grade = db.query(Grade).filter(Grade.grade_id == grade_id).first()
    if grade is None:
        raise HTTPException(status_code=404, detail="Grade not found")

    grade.grade = grade_data.grade
    db.commit()
    db.refresh(grade)
    return grade
# delete a grade
@app.delete("/grades/{grade_id}", status_code=204)
def delete_grade(grade_id: int, db: Session = Depends(get_db)):
    grade = db.query(Grade).filter(Grade.grade_id == grade_id).first()
    if grade is None:
        raise HTTPException(status_code=404, detail="Grade not found")

    db.delete(grade)
    db.commit()
    return None
# REPORTS (the database calculates the averages)
# average grade of each student
@app.get("/reports/student-averages", response_model=list[StudentAverage])
def student_averages(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Student.student_id,
            Student.full_name,
            func.round(func.avg(Grade.grade), 2).label("average_grade"),
            func.count(Grade.grade_id).label("courses_taken"),
        )
        .join(Grade, Grade.student_id == Student.student_id)
        .group_by(Student.student_id, Student.full_name)
        .order_by(Student.student_id)
        .all()
    )
    return rows
# average grade of each course
@app.get("/reports/course-averages", response_model=list[CourseAverage])
def course_averages(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Course.course_id,
            Course.course_name,
            func.round(func.avg(Grade.grade), 2).label("average_grade"),
            func.count(Grade.grade_id).label("students_graded"),
        )
        .join(Grade, Grade.course_id == Course.course_id)
        .group_by(Course.course_id, Course.course_name)
        .order_by(Course.course_id)
        .all()
    )
    return rows
