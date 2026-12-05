package com.academia.hostel.controller;

import com.academia.hostel.dto.*;
import com.academia.hostel.service.HostelRoomService;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/**
 * Estate employee (ADMIN) API for use case 7.1.
 * Access is restricted to ROLE_ADMIN in SecurityConfig.
 */
@RestController
@RequestMapping("/api/rooms")
@RequiredArgsConstructor
public class RoomController {

    private final HostelRoomService roomService;

    /** View all rooms, optionally filtered by availability, floor, hostel and free text. */
    @GetMapping
    public RoomListResponse listRooms(
            @RequestParam(required = false) RoomStatus status,
            @RequestParam(required = false) @Min(value = 0, message = "Floor cannot be negative")
            @Max(value = 50, message = "Floor must be at most 50") Integer floor,
            @RequestParam(required = false) @Size(max = 50, message = "Hostel name is too long") String hostel,
            @RequestParam(required = false) @Size(max = 50, message = "Search text is too long") String search) {
        return roomService.listRooms(status, floor, hostel, search);
    }

    @GetMapping("/filters")
    public RoomFilterOptions filterOptions() {
        return roomService.getFilterOptions();
    }

    @GetMapping("/{roomId}")
    public RoomResponse getRoom(@PathVariable @Positive(message = "Room id must be positive") Long roomId) {
        return roomService.getRoom(roomId);
    }

    /** Allocate an available room to a student. */
    @PostMapping("/{roomId}/allocation")
    public RoomResponse allocate(@PathVariable @Positive(message = "Room id must be positive") Long roomId,
                                 @Valid @RequestBody AllocationRequest request) {
        return roomService.allocate(roomId, request.studentId());
    }

    /** Modify the present allocation: give the room to another student. */
    @PutMapping("/{roomId}/allocation")
    public RoomResponse reallocate(@PathVariable @Positive(message = "Room id must be positive") Long roomId,
                                   @Valid @RequestBody AllocationRequest request) {
        return roomService.reallocate(roomId, request.studentId());
    }

    /** Remove the present allocation (room becomes available). */
    @DeleteMapping("/{roomId}/allocation")
    public RoomResponse vacate(@PathVariable @Positive(message = "Room id must be positive") Long roomId) {
        return roomService.vacate(roomId);
    }

    /** Modify the present allocation: move the occupant to another available room. */
    @PostMapping("/{roomId}/transfer")
    public RoomResponse transfer(@PathVariable @Positive(message = "Room id must be positive") Long roomId,
                                 @Valid @RequestBody TransferRequest request) {
        return roomService.transfer(roomId, request.targetRoomId());
    }
}
