package com.academia.hostel.controller;

import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.OidcLoginRequestPostProcessor;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

import static org.hamcrest.Matchers.*;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.oidcLogin;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * End-to-end tests of use case 7.1 through the REST API (controller -> service -> JPA -> H2).
 * Seed data (src/test/resources/data.sql):
 * room 1 B-001 -> Alice(1), room 2 B-002 free, room 3 B-101 free, room 4 A-001 -> Bob(2), Carol(3) has no room.
 * Each test runs in a transaction that is rolled back.
 */
@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class RoomControllerIntegrationTest {

    @Autowired
    private MockMvc mvc;

    private static OidcLoginRequestPostProcessor admin() {
        return oidcLogin().idToken(t -> t.claim("email", "estate@test.com"))
                .authorities(new SimpleGrantedAuthority("ROLE_ADMIN"));
    }

    private static OidcLoginRequestPostProcessor student(String email) {
        return oidcLogin().idToken(t -> t.claim("email", email))
                .authorities(new SimpleGrantedAuthority("ROLE_STUDENT"));
    }

    private static String studentBody(Object id) {
        return "{\"studentId\": " + id + "}";
    }

    @Nested
    class ViewAndFilter {

        @Test
        void listsAllRoomsWithOccupantAndCounts() throws Exception {
            mvc.perform(get("/api/rooms").with(admin()))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.total").value(4))
                    .andExpect(jsonPath("$.available").value(2))
                    .andExpect(jsonPath("$.allocated").value(2))
                    .andExpect(jsonPath("$.rooms[?(@.roomNumber=='B-001')].student.rollNumber").value(contains("MT2026001")))
                    .andExpect(jsonPath("$.rooms[?(@.roomNumber=='B-002')].status").value(contains("AVAILABLE")));
        }

        @Test
        void filtersByAvailabilityAndFloor() throws Exception {
            mvc.perform(get("/api/rooms").param("status", "AVAILABLE").param("floor", "0").with(admin()))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.total").value(1))
                    .andExpect(jsonPath("$.rooms[0].roomNumber").value("B-002"));
        }

        @Test
        void filtersByHostelAndSearchText() throws Exception {
            mvc.perform(get("/api/rooms").param("hostel", "aryabhata").with(admin()))
                    .andExpect(jsonPath("$.total").value(1));
            mvc.perform(get("/api/rooms").param("search", "alice").with(admin()))
                    .andExpect(jsonPath("$.total").value(1))
                    .andExpect(jsonPath("$.rooms[0].roomNumber").value("B-001"));
        }

        @Test
        void returnsFilterOptions() throws Exception {
            mvc.perform(get("/api/rooms/filters").with(admin()))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.hostels", contains("Aryabhata", "Bhaskara")))
                    .andExpect(jsonPath("$.floors", contains(0, 1)));
        }

        @Test
        void invalidStatusFilterIs400() throws Exception {
            mvc.perform(get("/api/rooms").param("status", "FREE").with(admin()))
                    .andExpect(status().isBadRequest())
                    .andExpect(jsonPath("$.message", containsString("AVAILABLE")));
        }

        @Test
        void negativeFloorIs400() throws Exception {
            mvc.perform(get("/api/rooms").param("floor", "-1").with(admin()))
                    .andExpect(status().isBadRequest())
                    .andExpect(jsonPath("$.fieldErrors.floor").value("Floor cannot be negative"));
        }

        @Test
        void nonNumericRoomIdIs400() throws Exception {
            mvc.perform(get("/api/rooms/abc").with(admin()))
                    .andExpect(status().isBadRequest());
        }

        @Test
        void unknownRoomIs404() throws Exception {
            mvc.perform(get("/api/rooms/999").with(admin()))
                    .andExpect(status().isNotFound())
                    .andExpect(jsonPath("$.message").value("Room with id 999 was not found"));
        }

        @Test
        void listsStudentsWithoutRoom() throws Exception {
            mvc.perform(get("/api/students/without-room").with(admin()))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$", hasSize(1)))
                    .andExpect(jsonPath("$[0].rollNumber").value("MT2026003"));
        }
    }

    @Nested
    class Allocate {

        @Test
        void allocatesAvailableRoom() throws Exception {
            mvc.perform(post("/api/rooms/2/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(3)))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.status").value("ALLOCATED"))
                    .andExpect(jsonPath("$.student.rollNumber").value("MT2026003"));
        }

        @Test
        void allocatingAnAllocatedRoomIs409() throws Exception {
            mvc.perform(post("/api/rooms/1/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(3)))
                    .andExpect(status().isConflict())
                    .andExpect(jsonPath("$.message", containsString("already allocated to MT2026001")));
        }

        @Test
        void studentWhoAlreadyHasARoomIs409() throws Exception {
            mvc.perform(post("/api/rooms/2/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(1)))
                    .andExpect(status().isConflict())
                    .andExpect(jsonPath("$.message", containsString("already allocated room B-001")));
        }

        @Test
        void unknownStudentIs404() throws Exception {
            mvc.perform(post("/api/rooms/2/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(999)))
                    .andExpect(status().isNotFound());
        }

        @Test
        void unknownRoomIs404() throws Exception {
            mvc.perform(post("/api/rooms/999/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(3)))
                    .andExpect(status().isNotFound());
        }

        @Test
        void missingStudentIdIs400WithFieldError() throws Exception {
            mvc.perform(post("/api/rooms/2/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content("{}"))
                    .andExpect(status().isBadRequest())
                    .andExpect(jsonPath("$.fieldErrors.studentId").value("Student is required"));
        }

        @Test
        void negativeStudentIdIs400() throws Exception {
            mvc.perform(post("/api/rooms/2/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(-5)))
                    .andExpect(status().isBadRequest());
        }

        @Test
        void malformedJsonIs400() throws Exception {
            mvc.perform(post("/api/rooms/2/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content("{studentId:"))
                    .andExpect(status().isBadRequest())
                    .andExpect(jsonPath("$.message").value("Request body is missing or is not valid JSON"));
        }

        @Test
        void wrongContentTypeIs415() throws Exception {
            mvc.perform(post("/api/rooms/2/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.TEXT_PLAIN).content("3"))
                    .andExpect(status().isUnsupportedMediaType());
        }

        @Test
        void missingCsrfTokenIs403() throws Exception {
            mvc.perform(post("/api/rooms/2/allocation").with(admin())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(3)))
                    .andExpect(status().isForbidden());
        }
    }

    @Nested
    class ModifyAllocation {

        @Test
        void reallocatesRoomToAnotherStudent() throws Exception {
            mvc.perform(put("/api/rooms/1/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(3)))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.student.rollNumber").value("MT2026003"));
            // Alice lost the room, so she is now in the "without room" list
            mvc.perform(get("/api/students/without-room").with(admin()))
                    .andExpect(jsonPath("$[*].rollNumber", contains("MT2026001")));
        }

        @Test
        void reallocatingAnAvailableRoomIs409() throws Exception {
            mvc.perform(put("/api/rooms/2/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(3)))
                    .andExpect(status().isConflict());
        }

        @Test
        void reallocatingToSameStudentIs400() throws Exception {
            mvc.perform(put("/api/rooms/1/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(1)))
                    .andExpect(status().isBadRequest());
        }

        @Test
        void reallocatingToStudentWithAnotherRoomIs409() throws Exception {
            mvc.perform(put("/api/rooms/1/allocation").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(2)))
                    .andExpect(status().isConflict());
        }

        @Test
        void transfersOccupantToAvailableRoom() throws Exception {
            mvc.perform(post("/api/rooms/1/transfer").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content("{\"targetRoomId\": 3}"))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.roomNumber").value("B-101"))
                    .andExpect(jsonPath("$.student.rollNumber").value("MT2026001"));
            mvc.perform(get("/api/rooms/1").with(admin()))
                    .andExpect(jsonPath("$.status").value("AVAILABLE"));
        }

        @Test
        void transferToAllocatedRoomIs409() throws Exception {
            mvc.perform(post("/api/rooms/1/transfer").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content("{\"targetRoomId\": 4}"))
                    .andExpect(status().isConflict());
        }

        @Test
        void transferFromAvailableRoomIs409() throws Exception {
            mvc.perform(post("/api/rooms/2/transfer").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content("{\"targetRoomId\": 3}"))
                    .andExpect(status().isConflict());
        }

        @Test
        void transferToSameRoomIs400() throws Exception {
            mvc.perform(post("/api/rooms/1/transfer").with(admin()).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content("{\"targetRoomId\": 1}"))
                    .andExpect(status().isBadRequest());
        }

        @Test
        void vacatesAllocatedRoom() throws Exception {
            mvc.perform(delete("/api/rooms/1/allocation").with(admin()).with(csrf()))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.status").value("AVAILABLE"));
        }

        @Test
        void vacatingAvailableRoomIs409() throws Exception {
            mvc.perform(delete("/api/rooms/2/allocation").with(admin()).with(csrf()))
                    .andExpect(status().isConflict())
                    .andExpect(jsonPath("$.message", containsString("already available")));
        }
    }

    @Nested
    class AccessControl {

        @Test
        void anonymousUserGets401Json() throws Exception {
            mvc.perform(get("/api/rooms"))
                    .andExpect(status().isUnauthorized())
                    .andExpect(jsonPath("$.message").value("Please log in to continue"));
        }

        @Test
        void studentCannotUseEstateApi() throws Exception {
            mvc.perform(get("/api/rooms").with(student("alice@test.com")))
                    .andExpect(status().isForbidden());
            mvc.perform(post("/api/rooms/2/allocation").with(student("alice@test.com")).with(csrf())
                            .contentType(MediaType.APPLICATION_JSON).content(studentBody(3)))
                    .andExpect(status().isForbidden());
        }

        @Test
        void adminCannotUseStudentApi() throws Exception {
            mvc.perform(get("/api/student/room").with(admin()))
                    .andExpect(status().isForbidden());
        }

        @Test
        void meReturnsRole() throws Exception {
            mvc.perform(get("/api/auth/me").with(admin()))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.role").value("ADMIN"))
                    .andExpect(jsonPath("$.email").value("estate@test.com"));
        }

        @Test
        void unsupportedMethodIs405() throws Exception {
            mvc.perform(patch("/api/rooms/1/allocation").with(admin()).with(csrf()))
                    .andExpect(status().isMethodNotAllowed());
        }

        @Test
        void unknownApiEndpointIs404() throws Exception {
            mvc.perform(get("/api/rooms/1/unknown").with(admin()))
                    .andExpect(status().isNotFound());
        }
    }

    @Nested
    class StudentPortal {

        @Test
        void studentSeesOwnRoom() throws Exception {
            mvc.perform(get("/api/student/room").with(student("alice@test.com")))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.student.rollNumber").value("MT2026001"))
                    .andExpect(jsonPath("$.room.roomNumber").value("B-001"));
        }

        @Test
        void studentWithoutRoomSeesNullRoom() throws Exception {
            mvc.perform(get("/api/student/room").with(student("carol@test.com")))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$.room").doesNotExist());
        }

        @Test
        void studentSeesAvailableRooms() throws Exception {
            mvc.perform(get("/api/student/available-rooms").with(student("alice@test.com")))
                    .andExpect(status().isOk())
                    .andExpect(jsonPath("$", hasSize(2)));
        }
    }
}
