package com.academia.hostel.dto;

/** What a logged-in student sees: who they are and their room (null if not allocated). */
public record MyRoomResponse(
        StudentSummary student,
        RoomResponse room) {
}
