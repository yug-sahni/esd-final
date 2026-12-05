package com.academia.hostel.dto;

import java.util.List;

/** Values used to populate the filter drop-downs on the estate screen. */
public record RoomFilterOptions(
        List<String> hostels,
        List<Integer> floors) {
}
