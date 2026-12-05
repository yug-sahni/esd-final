package com.academia.hostel.dto;

import java.util.List;

/** Filtered list of rooms together with counts for the summary cards. */
public record RoomListResponse(
        long total,
        long available,
        long allocated,
        List<RoomResponse> rooms) {
}
