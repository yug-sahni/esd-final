package com.academia.hostel.service;

import com.academia.hostel.dto.RoomFilterOptions;
import com.academia.hostel.dto.RoomListResponse;
import com.academia.hostel.dto.RoomResponse;
import com.academia.hostel.dto.RoomStatus;
import com.academia.hostel.entity.HostelRoom;
import com.academia.hostel.entity.Student;
import com.academia.hostel.exception.AllocationConflictException;
import com.academia.hostel.exception.BadRequestException;
import com.academia.hostel.exception.ResourceNotFoundException;
import com.academia.hostel.mapper.HostelMapper;
import com.academia.hostel.repository.HostelRoomRepository;
import com.academia.hostel.repository.StudentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

import static com.academia.hostel.repository.HostelRoomSpecifications.*;

/**
 * Business logic of use case 7.1: viewing / filtering rooms and allocating,
 * re-allocating, transferring and vacating them. Every rule is checked here
 * and reported with a meaningful exception (never a raw DB error).
 */
@Slf4j
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class HostelRoomService {

    private static final Sort ROOM_ORDER = Sort.by("name", "floor", "roomNumber");

    private final HostelRoomRepository roomRepository;
    private final StudentRepository studentRepository;
    private final HostelMapper mapper;

    // ------------------------------------------------------------ queries

    public RoomListResponse listRooms(RoomStatus status, Integer floor, String hostel, String search) {
        Boolean available = status == null ? null : status == RoomStatus.AVAILABLE;
        Specification<HostelRoom> spec = Specification.allOf(
                available(available), onFloor(floor), inHostel(hostel), matches(search));

        List<RoomResponse> rooms = roomRepository.findAll(spec, ROOM_ORDER).stream()
                .map(mapper::toRoomResponse)
                .toList();
        long availableCount = rooms.stream().filter(r -> r.status() == RoomStatus.AVAILABLE).count();
        return new RoomListResponse(rooms.size(), availableCount, rooms.size() - availableCount, rooms);
    }

    public RoomResponse getRoom(Long roomId) {
        return mapper.toRoomResponse(roomRepository.findWithStudentById(roomId)
                .orElseThrow(() -> new ResourceNotFoundException("Room", roomId)));
    }

    public RoomFilterOptions getFilterOptions() {
        return new RoomFilterOptions(roomRepository.findDistinctHostelNames(), roomRepository.findDistinctFloors());
    }

    public List<RoomResponse> listAvailableRooms() {
        return roomRepository.findAll(available(true), ROOM_ORDER).stream()
                .map(mapper::toRoomResponse)
                .toList();
    }

    // ---------------------------------------------------------- commands

    /** Allocate an AVAILABLE room to a student who does not have a room yet. */
    @Transactional
    public RoomResponse allocate(Long roomId, Long studentId) {
        HostelRoom room = lockRoom(roomId);
        if (!room.isAvailable()) {
            throw new AllocationConflictException("Room " + label(room) + " is already allocated to "
                    + room.getStudent().getRollNumber() + ". Use 'Change student' to modify the allocation.");
        }
        Student student = findStudentWithoutRoom(studentId);

        room.setStudent(student);
        log.info("Allocated room {} to student {}", label(room), student.getRollNumber());
        return mapper.toRoomResponse(roomRepository.saveAndFlush(room));
    }

    /** Modify a present allocation: replace the occupant of an ALLOCATED room with another student. */
    @Transactional
    public RoomResponse reallocate(Long roomId, Long studentId) {
        HostelRoom room = lockRoom(roomId);
        if (room.isAvailable()) {
            throw new AllocationConflictException("Room " + label(room)
                    + " is not allocated to anyone. Use 'Allocate' instead.");
        }
        if (room.getStudent().getId().equals(studentId)) {
            throw new BadRequestException("Room " + label(room) + " is already allocated to "
                    + room.getStudent().getRollNumber());
        }
        Student newStudent = findStudentWithoutRoom(studentId);
        String previous = room.getStudent().getRollNumber();

        room.setStudent(newStudent);
        log.info("Re-allocated room {} from {} to {}", label(room), previous, newStudent.getRollNumber());
        return mapper.toRoomResponse(roomRepository.saveAndFlush(room));
    }

    /** Modify a present allocation: move the occupant of a room to another AVAILABLE room. */
    @Transactional
    public RoomResponse transfer(Long fromRoomId, Long toRoomId) {
        if (fromRoomId.equals(toRoomId)) {
            throw new BadRequestException("Source and target room must be different");
        }
        // Lock both rows in a fixed (id) order so that two opposite transfers cannot deadlock.
        HostelRoom first = lockRoom(Math.min(fromRoomId, toRoomId));
        HostelRoom second = lockRoom(Math.max(fromRoomId, toRoomId));
        HostelRoom from = first.getId().equals(fromRoomId) ? first : second;
        HostelRoom to = from == first ? second : first;

        if (from.isAvailable()) {
            throw new AllocationConflictException("Room " + label(from) + " is not allocated, nothing to transfer");
        }
        if (!to.isAvailable()) {
            throw new AllocationConflictException("Target room " + label(to) + " is already allocated to "
                    + to.getStudent().getRollNumber());
        }
        Student student = from.getStudent();

        // Free the old room first and flush, otherwise uk_hostel_student would be violated.
        from.setStudent(null);
        roomRepository.saveAndFlush(from);
        to.setStudent(student);
        log.info("Transferred student {} from room {} to {}", student.getRollNumber(), label(from), label(to));
        return mapper.toRoomResponse(roomRepository.saveAndFlush(to));
    }

    /** Remove the present allocation: the room becomes AVAILABLE. */
    @Transactional
    public RoomResponse vacate(Long roomId) {
        HostelRoom room = lockRoom(roomId);
        if (room.isAvailable()) {
            throw new AllocationConflictException("Room " + label(room) + " is already available");
        }
        String previous = room.getStudent().getRollNumber();
        room.setStudent(null);
        log.info("Vacated room {} (was {})", label(room), previous);
        return mapper.toRoomResponse(roomRepository.saveAndFlush(room));
    }

    // ----------------------------------------------------------- helpers

    private HostelRoom lockRoom(Long roomId) {
        return roomRepository.findByIdForUpdate(roomId)
                .orElseThrow(() -> new ResourceNotFoundException("Room", roomId));
    }

    private Student findStudentWithoutRoom(Long studentId) {
        Student student = studentRepository.findWithDomainById(studentId)
                .orElseThrow(() -> new ResourceNotFoundException("Student", studentId));
        roomRepository.findByStudentId(studentId).ifPresent(existing -> {
            throw new AllocationConflictException("Student " + student.getRollNumber()
                    + " is already allocated room " + label(existing)
                    + ". Vacate or transfer that room first.");
        });
        return student;
    }

    private static String label(HostelRoom room) {
        return room.getRoomNumber() + " (" + room.getName() + ")";
    }
}
