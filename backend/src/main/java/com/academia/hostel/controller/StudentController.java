package com.academia.hostel.controller;

import com.academia.hostel.dto.StudentSummary;
import com.academia.hostel.service.StudentService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/** Student look-ups needed by the estate employee (ADMIN). */
@RestController
@RequestMapping("/api/students")
@RequiredArgsConstructor
public class StudentController {

    private final StudentService studentService;

    @GetMapping("/without-room")
    public List<StudentSummary> studentsWithoutRoom() {
        return studentService.findStudentsWithoutRoom();
    }
}
