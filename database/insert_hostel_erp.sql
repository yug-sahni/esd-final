-- =====================================================================
-- Academic ERP : Use Case 7.1 - Student Hostel Room Allocation
-- insert_hostel_erp.sql
--
-- Seed / master data. Parent tables are populated before child tables.
-- The two Google accounts used for the demo are marked "LOGIN ACCOUNT":
-- they must be real Google accounts added as test users of the OAuth client.
-- =====================================================================

USE hostel_erp;

-- ---------------------------- departments ----------------------------
INSERT INTO departments (department_id, name, capacity) VALUES
    (1, 'Estate',   10),
    (2, 'Admin',    15),
    (3, 'Accounts', 10),
    (4, 'Outreach',  8);

-- ----------------------------- employees -----------------------------
-- Only employees of the Estate department get the ADMIN role.
INSERT INTO employees (employee_id, first_name, last_name, email, title, photograph_path, department) VALUES
    (1, 'Estate',  'Officer', 'yugsahni1729@gmail.com',  'Estate Officer',   'uploads/employees/1.jpg', 1),  -- LOGIN ACCOUNT (Admin)
    (2, 'Ramesh',  'Kumar',   'ramesh.kumar@example.com',  'Warden',           'uploads/employees/2.jpg', 1),
    (3, 'Sunita',  'Rao',     'sunita.rao@example.com',    'Registrar',        'uploads/employees/3.jpg', 2),
    (4, 'Arjun',   'Mehta',   'arjun.mehta@example.com',   'Accounts Officer', 'uploads/employees/4.jpg', 3);

-- ------------------------------ domains ------------------------------
INSERT INTO domains (domain_id, program, batch, capacity, qualification) VALUES
    (1, 'M.Tech CSE',   2026, 120, 'B.Tech / B.E. with valid GATE score'),
    (2, 'M.Tech ECE',   2026,  60, 'B.Tech / B.E. in ECE / EEE with valid GATE score'),
    (3, 'iM.Tech CSE',  2026, 150, 'Class XII with Physics and Mathematics'),
    (4, 'iM.Tech ECE',  2026,  60, 'Class XII with Physics and Mathematics'),
    (5, 'MS by Research', 2026, 30, 'B.Tech / M.Sc. with research interest');

-- ------------------------------ students -----------------------------
INSERT INTO students (student_id, roll_number, first_name, last_name, email, photograph_path, cgpa, total_credits, graduation_year, domain) VALUES
    (1,  'MT2026118',  'Yug',      'Sahni',     'yugnitasha@gmail.com',  'uploads/students/1.jpg',  8.50, 24, 2028, 1),  -- LOGIN ACCOUNT (Normal User)
    (2,  'MT2026001',  'Aarav',    'Sharma',    'aarav.sharma@example.com',   'uploads/students/2.jpg',  8.10, 24, 2028, 1),
    (3,  'MT2026002',  'Diya',     'Patel',     'diya.patel@example.com',     'uploads/students/3.jpg',  9.05, 24, 2028, 1),
    (4,  'MT2026005',  'Vihaan',   'Reddy',     'vihaan.reddy@example.com',   'uploads/students/4.jpg',  7.60, 20, 2028, 1),
    (5,  'MT2026006',  'Ananya',   'Iyer',      'ananya.iyer@example.com',    'uploads/students/5.jpg',  8.75, 24, 2028, 1),
    (6,  'MT2026007',  'Kabir',    'Singh',     'kabir.singh@example.com',    'uploads/students/6.jpg',  6.90, 16, 2028, 1),
    (7,  'MT2026043',  'Ishita',   'Nair',      'ishita.nair@example.com',    'uploads/students/7.jpg',  8.20, 24, 2028, 2),
    (8,  'MT2026044',  'Reyansh',  'Gupta',     'reyansh.gupta@example.com',  'uploads/students/8.jpg',  7.95, 24, 2028, 2),
    (9,  'MT2026045',  'Saanvi',   'Joshi',     'saanvi.joshi@example.com',   'uploads/students/9.jpg',  9.30, 24, 2028, 2),
    (10, 'MT2026047',  'Arjun',    'Verma',     'arjun.verma@example.com',    'uploads/students/10.jpg', 7.40, 20, 2028, 2),
    (11, 'IMT2026001', 'Myra',     'Desai',     'myra.desai@example.com',     'uploads/students/11.jpg', 8.60, 40, 2031, 3),
    (12, 'IMT2026002', 'Aditya',   'Kulkarni',  'aditya.kulkarni@example.com','uploads/students/12.jpg', 7.80, 40, 2031, 3),
    (13, 'IMT2026003', 'Kiara',    'Menon',     'kiara.menon@example.com',    'uploads/students/13.jpg', 9.10, 40, 2031, 3),
    (14, 'IMT2026004', 'Vivaan',   'Bose',      'vivaan.bose@example.com',    'uploads/students/14.jpg', 6.70, 36, 2031, 3),
    (15, 'IMT2026005', 'Aadhya',   'Pillai',    'aadhya.pillai@example.com',  'uploads/students/15.jpg', 8.00, 40, 2031, 3),
    (16, 'IMT2026051', 'Atharv',   'Chopra',    'atharv.chopra@example.com',  'uploads/students/16.jpg', 7.20, 40, 2031, 4),
    (17, 'IMT2026052', 'Navya',    'Saxena',    'navya.saxena@example.com',   'uploads/students/17.jpg', 8.90, 40, 2031, 4),
    (18, 'IMT2026053', 'Rudra',    'Malhotra',  'rudra.malhotra@example.com', 'uploads/students/18.jpg', 7.55, 36, 2031, 4),
    (19, 'MS2026013',  'Pari',     'Banerjee',  'pari.banerjee@example.com',  'uploads/students/19.jpg', 9.40, 12, 2028, 5),
    (20, 'MS2026014',  'Krish',    'Agarwal',   'krish.agarwal@example.com',  'uploads/students/20.jpg', 8.30, 12, 2028, 5);

-- ------------------------------- hostel ------------------------------
-- Two hostels, three floors each (0 = ground). student_id NULL = available.
INSERT INTO hostel (id, name, floor, room_number, student_id) VALUES
    -- Bhaskara hostel
    (1,  'Bhaskara',  0, 'B-001', 2),
    (2,  'Bhaskara',  0, 'B-002', 3),
    (3,  'Bhaskara',  0, 'B-003', NULL),
    (4,  'Bhaskara',  0, 'B-004', 4),
    (5,  'Bhaskara',  0, 'B-005', NULL),
    (6,  'Bhaskara',  1, 'B-101', 5),
    (7,  'Bhaskara',  1, 'B-102', NULL),
    (8,  'Bhaskara',  1, 'B-103', 7),
    (9,  'Bhaskara',  1, 'B-104', NULL),
    (10, 'Bhaskara',  1, 'B-105', NULL),
    (11, 'Bhaskara',  2, 'B-201', 8),
    (12, 'Bhaskara',  2, 'B-202', NULL),
    (13, 'Bhaskara',  2, 'B-203', NULL),
    (14, 'Bhaskara',  2, 'B-204', 9),
    (15, 'Bhaskara',  2, 'B-205', NULL),
    -- Aryabhata hostel
    (16, 'Aryabhata', 0, 'A-001', 11),
    (17, 'Aryabhata', 0, 'A-002', NULL),
    (18, 'Aryabhata', 0, 'A-003', 12),
    (19, 'Aryabhata', 0, 'A-004', NULL),
    (20, 'Aryabhata', 0, 'A-005', NULL),
    (21, 'Aryabhata', 1, 'A-101', 13),
    (22, 'Aryabhata', 1, 'A-102', NULL),
    (23, 'Aryabhata', 1, 'A-103', 16),
    (24, 'Aryabhata', 1, 'A-104', NULL),
    (25, 'Aryabhata', 1, 'A-105', NULL),
    (26, 'Aryabhata', 2, 'A-201', 19),
    (27, 'Aryabhata', 2, 'A-202', NULL),
    (28, 'Aryabhata', 2, 'A-203', NULL),
    (29, 'Aryabhata', 2, 'A-204', NULL),
    (30, 'Aryabhata', 2, 'A-205', NULL);
