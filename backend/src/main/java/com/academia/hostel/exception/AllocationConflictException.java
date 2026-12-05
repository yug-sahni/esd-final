package com.academia.hostel.exception;

/**
 * The request is valid but violates an allocation rule given the current state
 * (room already taken, student already has a room, ...). Mapped to HTTP 409.
 */
public class AllocationConflictException extends RuntimeException {

    public AllocationConflictException(String message) {
        super(message);
    }
}
