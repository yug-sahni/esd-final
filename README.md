# Academic ERP – Student Hostel Room Allocation (Use Case 7.1)

**Course:** CSE513B Enterprise Software Development – Mini Project
**Roll No:** MT2026118
**Use case:** 7.1 Student Hostel Room Allocation

> Allow the employee of estate to login and view all rooms. The list of rooms should display to whom
> the room is allocated or if it's available. The available rooms can be allocated to a particular
> student, or a present allocation may be modified. Allow the filtration of rooms by various criteria
> such as availability, floor etc.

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
database/   SQL scripts (create_*, alter_*, insert_*)
backend/    Spring Boot application
frontend/   React application
docs/       Database design document, demo guide
```
