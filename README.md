# Student Grades API
This is a FastAPI app for students, courses and grades.
The data is saved in PostgreSQL.
## 1. Create the database
Start Docker, then run:
```bash
docker start pg
docker exec pg psql -U postgres -c "CREATE DATABASE school"
docker exec -i pg psql -U postgres -d school < student_grades.sql
```
## 2. Make the .env file
Make a file named `.env` in this folder and write:
```
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/school
```
Change `YOUR_PASSWORD` to your Postgres password.
## 3. Install and run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev main.py
```
Open http://127.0.0.1:8000/docs in the browser.
To run the tests:
```bash
pytest -v
```
## 4. Delete student vs delete course
For a real school, I would not allow deleting a course that still has grades.
Grades are important records, and one wrong click should not delete all of them.
Deleting a student with their grades is okay, because that student is leaving.
