-- =====================================================================
-- Academic ERP : Use Case 7.1 - Student Hostel Room Allocation
-- create_hostel_erp.sql
--
-- Creates the schema and the tables (columns, primary keys, NOT NULL and
-- UNIQUE constraints only). Foreign keys, CHECK constraints and indexes
-- are added separately in alter_hostel_erp.sql so that tables can be
-- created in any order and the relationships are kept in one place.
--
-- Run order: create_hostel_erp.sql -> alter_hostel_erp.sql -> insert_hostel_erp.sql
-- =====================================================================

CREATE DATABASE IF NOT EXISTS hostel_erp
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE hostel_erp;

-- ---------------------------------------------------------------------
-- departments : university departments (Estate, Admin, Accounts, ...)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS departments (
    department_id   BIGINT       NOT NULL AUTO_INCREMENT,
    name            VARCHAR(50)  NOT NULL,
    capacity        INT          NOT NULL,
    CONSTRAINT pk_departments PRIMARY KEY (department_id),
    CONSTRAINT uk_departments_name UNIQUE (name)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- employees : staff of the university. An employee of the Estate
--             department is the ADMIN of this use case.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS employees (
    employee_id     BIGINT       NOT NULL AUTO_INCREMENT,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50),
    email           VARCHAR(100) NOT NULL,
    title           VARCHAR(50),
    photograph_path VARCHAR(255),
    department      BIGINT       NOT NULL,
    CONSTRAINT pk_employees PRIMARY KEY (employee_id),
    CONSTRAINT uk_employees_email UNIQUE (email)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- domains : academic programme of a student (M.Tech CSE, iM.Tech ECE ...)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS domains (
    domain_id       BIGINT       NOT NULL AUTO_INCREMENT,
    program         VARCHAR(50)  NOT NULL,
    batch           INT          NOT NULL,
    capacity        INT          NOT NULL,
    qualification   VARCHAR(100),
    CONSTRAINT pk_domains PRIMARY KEY (domain_id),
    CONSTRAINT uk_domains_program_batch UNIQUE (program, batch)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- students : the NORMAL USER of this use case and the occupant of a room
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS students (
    student_id      BIGINT       NOT NULL AUTO_INCREMENT,
    roll_number     VARCHAR(20)  NOT NULL,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50),
    email           VARCHAR(100) NOT NULL,
    photograph_path VARCHAR(255),
    cgpa            DECIMAL(4,2),
    total_credits   INT,
    graduation_year INT,
    domain          BIGINT       NOT NULL,
    CONSTRAINT pk_students PRIMARY KEY (student_id),
    CONSTRAINT uk_students_roll_number UNIQUE (roll_number),
    CONSTRAINT uk_students_email UNIQUE (email)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- hostel : one row per hostel room. student_id is NULL when the room is
--          available, otherwise it references the allocated student.
--          A student can occupy at most one room (unique student_id).
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS hostel (
    id              BIGINT       NOT NULL AUTO_INCREMENT,
    name            VARCHAR(50)  NOT NULL,
    floor           INT          NOT NULL,
    room_number     VARCHAR(10)  NOT NULL,
    student_id      BIGINT,
    CONSTRAINT pk_hostel PRIMARY KEY (id),
    CONSTRAINT uk_hostel_name_room UNIQUE (name, room_number),
    CONSTRAINT uk_hostel_student UNIQUE (student_id)
) ENGINE = InnoDB;
