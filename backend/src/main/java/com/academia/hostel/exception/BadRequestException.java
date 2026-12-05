package com.academia.hostel.exception;

/** The request itself does not make sense (e.g. transfer a room to itself). Mapped to HTTP 400. */
public class BadRequestException extends RuntimeException {

    public BadRequestException(String message) {
        super(message);
    }
}
