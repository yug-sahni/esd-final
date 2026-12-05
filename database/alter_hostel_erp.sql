-- =====================================================================
-- Academic ERP : Use Case 7.1 - Student Hostel Room Allocation
-- alter_hostel_erp.sql
--
-- Adds the relationships (foreign keys), domain CHECK constraints and
-- secondary indexes to the tables created by create_hostel_erp.sql.
-- =====================================================================

USE hostel_erp;

-- ---------------------------- foreign keys ---------------------------

-- Employee belongs to exactly one department (many-to-one).
-- A department that still has employees cannot be deleted.
ALTER TABLE employees
    ADD CONSTRAINT fk_employees_department
        FOREIGN KEY (department) REFERENCES departments (department_id)
        ON UPDATE CASCADE ON DELETE RESTRICT;

-- Student belongs to exactly one domain (many-to-one).
ALTER TABLE students
    ADD CONSTRAINT fk_students_domain
        FOREIGN KEY (domain) REFERENCES domains (domain_id)
        ON UPDATE CASCADE ON DELETE RESTRICT;

-- Room is allocated to at most one student, a student holds at most one
-- room (one-to-one, enforced by uk_hostel_student). If the student record
-- is removed the room automatically becomes available again.
ALTER TABLE hostel
    ADD CONSTRAINT fk_hostel_student
        FOREIGN KEY (student_id) REFERENCES students (student_id)
        ON UPDATE CASCADE ON DELETE SET NULL;

-- --------------------------- check constraints -----------------------

ALTER TABLE departments
    ADD CONSTRAINT chk_departments_capacity CHECK (capacity > 0);

ALTER TABLE domains
    ADD CONSTRAINT chk_domains_capacity CHECK (capacity > 0),
    ADD CONSTRAINT chk_domains_batch    CHECK (batch BETWEEN 2000 AND 2100);

ALTER TABLE students
    ADD CONSTRAINT chk_students_cgpa    CHECK (cgpa IS NULL OR cgpa BETWEEN 0 AND 10),
    ADD CONSTRAINT chk_students_credits CHECK (total_credits IS NULL OR total_credits >= 0);

ALTER TABLE hostel
    ADD CONSTRAINT chk_hostel_floor     CHECK (floor >= 0);

-- ------------------------------ indexes ------------------------------

-- Rooms are filtered by floor and by hostel name on the estate screen.
CREATE INDEX idx_hostel_floor ON hostel (floor);
CREATE INDEX idx_hostel_name_floor ON hostel (name, floor);

-- Note: the logged-in user's role is looked up by e-mail, which is already
-- indexed through the UNIQUE constraints on employees.email / students.email.
