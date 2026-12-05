package com.academia.hostel.security;

/** Application roles. ADMIN = Estate department employee, STUDENT = normal user. */
public enum Role {
    ADMIN,
    STUDENT;

    public String authority() {
        return "ROLE_" + name();
    }
}
