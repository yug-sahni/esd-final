package com.academia.hostel.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

/** Body of a transfer: the available room the current occupant should move to. */
public record TransferRequest(
        @NotNull(message = "Target room is required")
        @Positive(message = "Target room id must be a positive number")
        Long targetRoomId) {
}
