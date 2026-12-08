# Academic ERP – Student Hostel Room Allocation (Use Case 7.1)

**Course:** CSE513B Enterprise Software Development – Mini Project
**Roll No:** MT2026118
**Use case:** 7.1 Student Hostel Room Allocation
**GitHub repository:** <https://github.com/yug-sahni/esd-final>

> Allow the employee of estate to login and view all rooms. The list of rooms should display to whom
> the room is allocated or if it's available. The available rooms can be allocated to a particular
> student, or a present allocation may be modified. Allow the filtration of rooms by various criteria
> such as availability, floor etc.

## Documents

- **Project Report (PDF):** [docs/report/Project_Report_MT2026118.pdf](docs/report/Project_Report_MT2026118.pdf)
- **Database Design (PDF):** [docs/database-design/Database_Design_MT2026118.pdf](docs/database-design/Database_Design_MT2026118.pdf)

## Tech stack

| Layer     | Technology                                               |
|-----------|----------------------------------------------------------|
| Frontend  | React (Vite), React Router                               |
| Backend   | Spring Boot 3 (Web, Data JPA, Validation, Security, OAuth2 Client) |
| Database  | MySQL                                                    |
| Auth      | Google OAuth 2.0 / OpenID Connect with role-based access (RBAC) |

## Roles

| Role        | Who                                   | Can do                                                   |
|-------------|---------------------------------------|----------------------------------------------------------|
| **Admin**   | Employee of the *Estate* department   | View / filter all rooms, allocate, re-allocate, move, vacate |
| **Normal User** | Student                           | View own room allocation and the list of available rooms |

## Repository layout

```
database/   SQL scripts: create_*, alter_* (FKs, checks, indexes), insert_* (seed), drop_*
backend/    Spring Boot application (controller / service / repository / entity / dto / mapper / exception / security)
frontend/   React application (Vite)
docs/       report/Project_Report_MT2026118.pdf, database-design/Database_Design_MT2026118.pdf,
            DEMO_GUIDE.md, CHANGE_GUIDE.md
```

## Deliverables map

| Deliverable | Where |
|---|---|
| #1 Software: frontend, backend, Google OAuth + RBAC, validation, no 500s | `frontend/`, `backend/`, tests in `backend/src/test` |
| #2 Database design (single PDF) | [Database_Design_MT2026118.pdf](docs/database-design/Database_Design_MT2026118.pdf), scripts in `database/` |
| #3 Demo: normal flow, exception flow, OAuth roles, where to change what | `docs/DEMO_GUIDE.md`, `docs/CHANGE_GUIDE.md` |
| Project report (PDF) | [Project_Report_MT2026118.pdf](docs/report/Project_Report_MT2026118.pdf) |

## Running locally

**1. Database** (MySQL 8+)
```
mysql -u root -p < database/create_hostel_erp.sql
mysql -u root -p < database/alter_hostel_erp.sql
mysql -u root -p < database/insert_hostel_erp.sql
```
Before running `insert_hostel_erp.sql`, set the two lines marked `LOGIN ACCOUNT` to your Admin and Student Gmail addresses.

**2. Google OAuth client** (Google Cloud Console → APIs & Services → Credentials → OAuth client ID → Web application)
- Authorized redirect URI: `http://localhost:8080/login/oauth2/code/google`
- Create `backend/src/main/resources/application-secrets.properties` (git-ignored):
```
spring.security.oauth2.client.registration.google.client-id=YOUR_CLIENT_ID
spring.security.oauth2.client.registration.google.client-secret=YOUR_CLIENT_SECRET
```

**3. Backend** (Java 17, Maven), on http://localhost:8080
```
cd backend
mvn spring-boot:run        # mvn test runs the 42 integration tests on H2
```
DB settings default to `root/root@localhost:3306/hostel_erp`. Override them with `DB_USERNAME`, `DB_PASSWORD`, `DB_HOST`, `DB_NAME`.

**4. Frontend** (Node 18+), on http://localhost:5173
```
cd frontend
npm install
npm run dev
```

## REST API

| Method | URL | Role | Purpose |
|---|---|---|---|
| GET | `/api/auth/me` | any | Current user and role |
| POST | `/api/auth/logout` | any | Log out |
| GET | `/api/rooms?status=&floor=&hostel=&search=` | ADMIN | List and filter rooms, with counts |
| GET | `/api/rooms/filters` | ADMIN | Hostel names and floors for the drop-downs |
| GET | `/api/rooms/{id}` | ADMIN | One room |
| POST | `/api/rooms/{id}/allocation` `{studentId}` | ADMIN | Allocate an available room |
| PUT | `/api/rooms/{id}/allocation` `{studentId}` | ADMIN | Give the room to another student |
| DELETE | `/api/rooms/{id}/allocation` | ADMIN | Vacate the room |
| POST | `/api/rooms/{id}/transfer` `{targetRoomId}` | ADMIN | Move the occupant to an available room |
| GET | `/api/students/without-room` | ADMIN | Students who can be allocated |
| GET | `/api/student/room` | STUDENT | Own allocation |
| GET | `/api/student/available-rooms` | STUDENT | Rooms still available |

Errors are always JSON: `{timestamp, status, error, message, path, fieldErrors}`. The statuses are 400, 401, 403, 404, 405, 409 and 415.
