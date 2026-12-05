# Demo Guide (Deliverable #3)

Run `database/*.sql`, start the backend (`mvn spring-boot:run`) and the frontend (`npm run dev`),
then open http://localhost:5173. Reset the data between rehearsals with
`drop_hostel_erp.sql`, then `create`, `alter`, `insert`.

Seed data: 30 rooms (Bhaskara and Aryabhata, floors 0–2), 12 allocated, 20 students
(8 without a room).

## 3c. Google OAuth login with both roles

| Step | Account | Expected |
|---|---|---|
| 1 | Admin Gmail (an Estate employee in `employees`) | Redirected to **/admin/rooms**, navbar shows "Estate Admin" |
| 2 | Log out, then the Student Gmail (in `students`) | Redirected to **/student**, navbar shows "Student" |
| 3 | As the student, open `http://localhost:5173/admin/rooms` | Redirected to the **403** page |
| 4 | As the student, open `http://localhost:8080/api/rooms` | JSON **403** "You do not have permission…" |
| 5 | Log in with a Gmail that is in neither table | Back on the login page with "…is not registered in the Academic ERP." |
| 6 | Logged out, open `http://localhost:8080/api/rooms` | JSON **401** "Please log in to continue" |

How the role is decided: `RoleBasedOidcUserService.resolveRole()` checks the e-mail Google verified.
An employee of the **Estate** department gets ADMIN. A student gets STUDENT. An employee of
another department, or an unknown account, is refused.

## 3a. Normal flow (Admin)

1. **View all rooms.** The table shows each room's hostel, floor, room number, status, and the
   student it is allocated to (name, roll number, domain). The cards show Total, Available and Allocated.
2. **Filter.** Set Availability = Available, then Floor = Ground, then Hostel = Aryabhata. Type
   `MT2026001` in Search to find a room by the occupant's roll number. Press Reset.
3. **Allocate.** On an available room (e.g. B-003), click **Allocate**, search `IMT2026004`,
   select the student and click Allocate. A toast confirms it and the row changes to Allocated.
4. **Modify the allocation:**
   - **Change student:** on B-003, give the room to another student without a room.
     The previous occupant now appears in the "without a room" list.
   - **Move:** on an allocated room, click **Move** and pick an available room. The old room becomes available.
   - **Vacate:** on an allocated room, confirm. The room becomes available.
5. **Student view.** Log in as the student. They see their profile, their room (or "not allocated yet")
   and the list of available rooms. Allocate a room to that student as Admin, reload the student
   page, and the room appears.

## 3b. Exception flow (error handling, never a 500)

From the UI:

| Action | Result |
|---|---|
| Open Allocate and click Allocate without choosing a student | Inline "Please select a student" (client-side check) |
| Open Allocate on room X in **two tabs**, allocate in tab 1, then submit in tab 2 | **409** "Room X is already allocated to …" shown in the dialog |
| In tab 2 pick a student that tab 1 just placed | **409** "Student … is already allocated room …" |
| Open Move in two tabs, move in tab 1, then use the same target room in tab 2 | **409** "Target room … is already allocated" |
| Vacate the same room in two tabs | Second one: **409** "Room … is already available" |
| Stop the backend and click Refresh | "Cannot reach the server. Is the backend running?" |

Directly against the API (log in first in the browser, then open these URLs):

| Request | Result |
|---|---|
| `GET /api/rooms?status=FREE` | 400 "Invalid value 'FREE' for 'status': expected one of [AVAILABLE, ALLOCATED]" |
| `GET /api/rooms?floor=-1` | 400 with `fieldErrors.floor` "Floor cannot be negative" |
| `GET /api/rooms/abc` | 400 "expected a number" |
| `GET /api/rooms/999` | 404 "Room with id 999 was not found" |
| `GET /api/whatever` | 404 "No endpoint GET /api/whatever" |
| POST without a CSRF token / body `{}` / bad JSON | 403 / 400 with `fieldErrors.studentId` / 400 "not valid JSON" |

All of these responses come from `GlobalExceptionHandler`, `JsonSecurityHandlers` and Spring
Security. `server.error.include-stacktrace=never`, so stack traces are never returned.

The automated proof is in `backend/src/test`: 42 tests cover every row above. Run them with `mvn test`.
