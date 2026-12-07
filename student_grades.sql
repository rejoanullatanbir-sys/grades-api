-- delete old tables first, so this file can be run again
drop table if exists grades;
drop table if exists courses;
drop table if exists students;

-- Creating the tables students, courses, grades
create table students (
    student_id       serial        primary key,
    full_name        varchar(100)  not null,
    email            varchar(250)  not null unique,
    birth_date       date,
    enrollment_date  date          not null default current_date
);

create table courses (
    course_id       serial        primary key,
    course_name     varchar(100)  not null,
    instructor_name varchar(100)  not null,
    credits         integer       not null check ( credits > 0 )
);

create table grades (
    grade_id        serial        primary key,
    student_id      integer       not null references students (student_id),
    course_id       integer       not null references courses ( course_id),
    grade           numeric(5,2)  not null check (grade between 0 and 100),
    unique (student_id, course_id)
    
    
);

-- Inserting values courses, students, grades
insert into courses (course_name, instructor_name, credits) values
    ('Databases',  'Silver',  3),
    ('Statistics', 'Habibur',  3),
    ('Algorithms', 'Lee He Soo', 4);

insert into students (full_name, email, birth_date) values
    ('Tamim', 'tamim@example.com', '2003-04-12'),
    ('Sakib',     'sakib@example.com',   null),
    ('Efaz',    'efaz@exmaple.com', '2004-09-30');

insert into grades (student_id, course_id, grade) values
    (1, 1, 92.50),  
    (1, 2, 88.00),   
    (2, 3, 75.00),   
    (3, 1, 81.00);   
-- Updating the values
update students
set    birth_date = '2002-11-05'
where  student_id = 2;

update students
set    email = 'efaz@example.com'
where  email = 'efaz@exmaple.com';
-- Deleting the values
delete from grades where student_id = 3;
delete from students where student_id = 3;

select * from students;

select s.full_name, c.course_name, g.grade
from   grades g
join   students s on s.student_id = g.student_id
join   courses  c on c.course_id  = g.course_id;
