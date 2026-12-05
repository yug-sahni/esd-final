INSERT INTO departments (department_id, name, capacity) VALUES (1, 'Estate', 10), (2, 'Accounts', 10);
INSERT INTO employees (employee_id, first_name, last_name, email, title, department)
VALUES (1, 'Estate', 'Officer', 'estate@test.com', 'Estate Officer', 1),
       (2, 'Acc', 'Officer', 'accounts@test.com', 'Accounts Officer', 2);
INSERT INTO domains (domain_id, program, batch, capacity, qualification) VALUES (1, 'M.Tech CSE', 2026, 100, 'B.Tech');
INSERT INTO students (student_id, roll_number, first_name, last_name, email, domain) VALUES
    (1, 'MT2026001', 'Alice', 'A', 'alice@test.com', 1),
    (2, 'MT2026002', 'Bob',   'B', 'bob@test.com',   1),
    (3, 'MT2026003', 'Carol', 'C', 'carol@test.com', 1);
INSERT INTO hostel (id, name, floor, room_number, student_id) VALUES
    (1, 'Bhaskara', 0, 'B-001', 1),
    (2, 'Bhaskara', 0, 'B-002', NULL),
    (3, 'Bhaskara', 1, 'B-101', NULL),
    (4, 'Aryabhata', 0, 'A-001', 2);
