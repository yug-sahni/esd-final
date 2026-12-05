package com.academia.hostel.mapper;

import com.academia.hostel.dto.RoomResponse;
import com.academia.hostel.dto.RoomStatus;
import com.academia.hostel.dto.StudentSummary;
import com.academia.hostel.entity.Domain;
import com.academia.hostel.entity.HostelRoom;
import com.academia.hostel.entity.Student;
import org.springframework.stereotype.Component;

/** Converts entities to API DTOs so entities are never exposed by controllers. */
@Component
public class HostelMapper {

    public RoomResponse toRoomResponse(HostelRoom room) {
        Student student = room.getStudent();
        return new RoomResponse(
                room.getId(),
                room.getName(),
                room.getFloor(),
                room.getRoomNumber(),
                student == null ? RoomStatus.AVAILABLE : RoomStatus.ALLOCATED,
                student == null ? null : toStudentSummary(student));
    }

    public StudentSummary toStudentSummary(Student student) {
        Domain domain = student.getDomain();
        return new StudentSummary(
                student.getId(),
                student.getRollNumber(),
                student.getFullName(),
                student.getEmail(),
                domain == null ? null : domain.getProgram() + " " + domain.getBatch(),
                student.getPhotographPath());
    }
}
