package com.academia.hostel.controller;

import com.academia.hostel.dto.MyRoomResponse;
import com.academia.hostel.dto.RoomResponse;
import com.academia.hostel.service.HostelRoomService;
import com.academia.hostel.service.StudentService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/** Read-only API for the logged-in student (NORMAL USER). Restricted to ROLE_STUDENT. */
@RestController
@RequestMapping("/api/student")
@RequiredArgsConstructor
public class StudentPortalController {

    private final StudentService studentService;
    private final HostelRoomService roomService;

    @GetMapping("/room")
    public MyRoomResponse myRoom(@AuthenticationPrincipal OidcUser user) {
        return studentService.getMyRoom(user.getEmail());
    }

    @GetMapping("/available-rooms")
    public List<RoomResponse> availableRooms() {
        return roomService.listAvailableRooms();
    }
}
