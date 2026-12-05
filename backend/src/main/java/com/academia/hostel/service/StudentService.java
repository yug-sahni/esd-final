package com.academia.hostel.service;

import com.academia.hostel.dto.MyRoomResponse;
import com.academia.hostel.dto.StudentSummary;
import com.academia.hostel.entity.Student;
import com.academia.hostel.exception.ResourceNotFoundException;
import com.academia.hostel.mapper.HostelMapper;
import com.academia.hostel.repository.HostelRoomRepository;
import com.academia.hostel.repository.StudentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class StudentService {

    private final StudentRepository studentRepository;
    private final HostelRoomRepository roomRepository;
    private final HostelMapper mapper;

    /** Students who can be picked in the "Allocate" / "Change student" drop-down. */
    public List<StudentSummary> findStudentsWithoutRoom() {
        return studentRepository.findStudentsWithoutRoom().stream()
                .map(mapper::toStudentSummary)
                .toList();
    }

    /** The logged-in student's own allocation (room is null if none). */
    public MyRoomResponse getMyRoom(String email) {
        Student student = studentRepository.findByEmailIgnoreCase(email)
                .orElseThrow(() -> new ResourceNotFoundException("No student record for " + email));
        return new MyRoomResponse(
                mapper.toStudentSummary(student),
                roomRepository.findByStudentId(student.getId()).map(mapper::toRoomResponse).orElse(null));
    }
}
