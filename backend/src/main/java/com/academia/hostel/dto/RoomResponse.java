package com.academia.hostel.dto;

/** One row of the room list. {@code student} is null when the room is available. */
public record RoomResponse(
        Long id,
        String hostelName,
        Integer floor,
        String roomNumber,
        RoomStatus status,
        StudentSummary student) {
}
