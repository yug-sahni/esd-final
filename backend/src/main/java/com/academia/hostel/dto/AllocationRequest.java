package com.academia.hostel.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

/** Body of allocate / re-allocate: the student who should occupy the room. */
public record AllocationRequest(
        @NotNull(message = "Student is required")
        @Positive(message = "Student id must be a positive number")
        Long studentId) {
}
