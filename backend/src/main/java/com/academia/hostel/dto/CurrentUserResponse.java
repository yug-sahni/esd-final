package com.academia.hostel.dto;

/** The logged-in user as returned by /api/auth/me. */
public record CurrentUserResponse(
        String email,
        String name,
        String pictureUrl,
        String role) {
}
