package com.academia.hostel.dto;

/** Minimal student information shown next to a room / in the allocation drop-down. */
public record StudentSummary(
        Long id,
        String rollNumber,
        String fullName,
        String email,
        String domain,
        String photographPath) {
}
