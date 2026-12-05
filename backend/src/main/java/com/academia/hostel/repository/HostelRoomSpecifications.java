package com.academia.hostel.repository;

import com.academia.hostel.entity.HostelRoom;
import com.academia.hostel.entity.Student;
import jakarta.persistence.criteria.Join;
import jakarta.persistence.criteria.JoinType;
import org.springframework.data.jpa.domain.Specification;

/** Composable filters for the estate room list. A null argument means "no filter". */
public final class HostelRoomSpecifications {

    private HostelRoomSpecifications() {
    }

    public static Specification<HostelRoom> available(Boolean available) {
        if (available == null) {
            return null;
        }
        return (root, query, cb) -> available ? cb.isNull(root.get("student")) : cb.isNotNull(root.get("student"));
    }

    public static Specification<HostelRoom> onFloor(Integer floor) {
        return floor == null ? null : (root, query, cb) -> cb.equal(root.get("floor"), floor);
    }

    public static Specification<HostelRoom> inHostel(String hostelName) {
        if (hostelName == null || hostelName.isBlank()) {
            return null;
        }
        return (root, query, cb) -> cb.equal(cb.lower(root.get("name")), hostelName.trim().toLowerCase());
    }

    /** Free-text search on room number, student roll number or student name. */
    public static Specification<HostelRoom> matches(String search) {
        if (search == null || search.isBlank()) {
            return null;
        }
        String like = "%" + search.trim().toLowerCase() + "%";
        return (root, query, cb) -> {
            Join<HostelRoom, Student> student = root.join("student", JoinType.LEFT);
            return cb.or(
                    cb.like(cb.lower(root.get("roomNumber")), like),
                    cb.like(cb.lower(student.get("rollNumber")), like),
                    cb.like(cb.lower(student.get("firstName")), like),
                    cb.like(cb.lower(student.get("lastName")), like));
        };
    }
}
