# Where to Change What (Deliverable 3d: viva preparation)

## Request flow

```
React page/component  ->  src/api/*.js  ->  (Vite proxy /api)  ->  SecurityConfig (RBAC)
  ->  Controller (validation)  ->  Service (business rules, @Transactional)
  ->  Repository / Specification (JPA)  ->  Entity  <->  MySQL table (database/*.sql)
  <-  Mapper (Entity -> DTO)  <-  JSON  /  errors: GlobalExceptionHandler -> ErrorResponse
```

## Layer map (backend: `backend/src/main/java/com/academia/hostel`)

| Layer | Files | Responsibility |
|---|---|---|
| Config | `config/SecurityConfig.java` | URL → role rules, Google login, CSRF, CORS, logout, login redirects |
| Security | `security/RoleBasedOidcUserService.java`, `Role.java`, `JsonSecurityHandlers.java` | Google user → ADMIN/STUDENT from the DB; JSON 401/403 |
| Controller | `controller/RoomController.java` (admin), `StudentController.java` (admin), `StudentPortalController.java` (student), `AuthController.java` | HTTP mapping, `@Valid` / parameter constraints |
| Service | `service/HostelRoomService.java`, `StudentService.java` | All allocation rules, row locking, transactions |
| Repository | `repository/HostelRoomRepository.java`, `HostelRoomSpecifications.java`, `StudentRepository.java`, `EmployeeRepository.java` | Queries, dynamic filters, `SELECT … FOR UPDATE` |
| Entity | `entity/*.java` | Mapped 1:1 to the tables (`ddl-auto=validate`) |
| DTO / Mapper | `dto/*.java`, `mapper/HostelMapper.java` | API shapes; entities are never returned directly |
| Errors | `exception/*.java` | Custom exceptions → 400/404/409; fallback 500 without internals |

Frontend (`frontend/src`): `api/` (HTTP), `context/AuthContext.jsx` (current user and role),
`components/ProtectedRoute.jsx` (client-side RBAC), `pages/AdminRoomsPage.jsx`,
`pages/StudentHomePage.jsx`, `components/*Dialog.jsx` (actions), `RoomFilters.jsx`, `RoomTable.jsx`.

## Worked examples

### 1. Add a new filter (e.g. by student domain)
1. `repository/HostelRoomSpecifications.java`: add `inDomain(Long domainId)`, which joins `student` and then `domain`.
2. `service/HostelRoomService.listRooms(...)`: add the parameter and include it in `Specification.allOf(...)`.
3. `controller/RoomController.listRooms(...)`: add `@RequestParam(required = false) @Positive Long domainId`.
4. Frontend: add a `<select>` in `components/RoomFilters.jsx`, add the key to `EMPTY_FILTERS`, and pass it in `getRooms(...)` in `pages/AdminRoomsPage.jsx`.
5. Test: add a case in `RoomControllerIntegrationTest.ViewAndFilter`.

### 2. Add a column to rooms (e.g. `room_type` SINGLE/DOUBLE)
1. DB: new `database/alter_hostel_erp_room_type.sql` with `ALTER TABLE hostel ADD COLUMN room_type VARCHAR(10) NOT NULL DEFAULT 'SINGLE'` plus a CHECK. Update `insert_*.sql` and the design PDF (`docs/database-design/Database_Design_MT2026118.pdf`).
2. `entity/HostelRoom.java`: add the field. Otherwise `validate` fails at startup, which is a useful safety net.
3. `dto/RoomResponse.java` + `mapper/HostelMapper.toRoomResponse`: expose it.
4. `components/RoomTable.jsx`: add a column.

### 3. Rooms with capacity > 1 (shared rooms)
This changes the multiplicity, so it is a real design change. The one-to-one `hostel.student_id` becomes a
new table `room_allocation(id, room_id FK, student_id FK UNIQUE, allocated_on)`, and `hostel` gets a `capacity` column.
Entity: `HostelRoom` gets `@OneToMany List<RoomAllocation>`. Service rule: "available" becomes `allocations.size() < capacity`.
Specification: availability becomes a subquery count.

### 4. Add / change a business rule (e.g. "only students of domain X in hostel Y")
Only in `service/HostelRoomService.findStudentWithoutRoom / allocate`: throw `AllocationConflictException`
with a clear message. It becomes a 409 automatically through `GlobalExceptionHandler`, and the dialog shows it.

### 5. Add a new role or give another department access
- A role decided from the data: `security/RoleBasedOidcUserService.resolveRole()` (e.g. Admin department → read-only role).
- New enum value in `security/Role.java`.
- Which URLs it can call: `config/SecurityConfig.authorizeHttpRequests`.
- Which pages it sees: `App.jsx` routes + `ProtectedRoute role=...`, and the login redirect in `SecurityConfig.onLoginSuccess`.

### 6. Change who the Admin / Student login accounts are
Data only: `employees.email` (department Estate) and `students.email`. No code change.

### 7. New error case / change an error message
Throw the matching custom exception from the service. For a new technical exception type, add an
`@ExceptionHandler` in `exception/GlobalExceptionHandler.java`. Body validation messages live on the DTO
annotations (`dto/AllocationRequest.java`).

### 8. Configuration
`backend/src/main/resources/application.properties`: DB URL/user (`DB_*` env vars), Google client
(`GOOGLE_CLIENT_ID/SECRET` or `application-secrets.properties`), and `app.frontend-url`.
Frontend: `vite.config.js` (proxy) and `.env` (`VITE_BACKEND_URL`).

## Design decisions to defend
- **FK in `hostel`** (not in `students`): the allocation is a room attribute, a single `UPDATE` changes it, and "available" means `student_id IS NULL`. `UNIQUE` makes the relationship one-to-one.
- **Pessimistic row lock** (`findByIdForUpdate`) on every change, and the unique constraint as a last line of defence. Two estate employees cannot double-allocate. Transfer locks both rooms in id order to avoid deadlock.
- **Transfer flushes the vacated room first**, otherwise `uk_hostel_student` would be violated mid-transaction.
- **RBAC from our DB, not from Google**: Google only proves the e-mail; the role comes from `employees`/`students`.
- **Session + CSRF** (cookie `XSRF-TOKEN` → header `X-XSRF-TOKEN`) because authentication uses a session cookie.
- **Scripts own the schema** (`ddl-auto=validate`).
- **Specifications** for filters: any combination of filters without writing a query per combination.
