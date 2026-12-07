# models.py
# These classes are the same as the tables in student_grades.sql
from datetime import date
from decimal import Decimal
from sqlalchemy import String, Integer, Date, Numeric, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
# students table
class Student(Base):
    __tablename__ = "students"

    student_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    # the database puts today's date here automatically
    enrollment_date: Mapped[date] = mapped_column(Date, server_default=func.current_date())
# courses table
class Course(Base):
    __tablename__ = "courses"

    course_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_name: Mapped[str] = mapped_column(String(100), nullable=False)
    instructor_name: Mapped[str] = mapped_column(String(100), nullable=False)
    credits: Mapped[int] = mapped_column(Integer, nullable=False)
# grades table
class Grade(Base):
    __tablename__ = "grades"

    grade_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.student_id"), nullable=False)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.course_id"), nullable=False)
    grade: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
