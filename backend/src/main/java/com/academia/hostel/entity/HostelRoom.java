package com.academia.hostel.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

/**
 * One hostel room. {@code student == null} means the room is available.
 * Table: hostel (one-to-one with students through the unique student_id FK).
 */
@Entity
@Table(name = "hostel",
        uniqueConstraints = {
                @UniqueConstraint(name = "uk_hostel_name_room", columnNames = {"name", "room_number"}),
                @UniqueConstraint(name = "uk_hostel_student", columnNames = {"student_id"})
        })
@Getter
@Setter
@NoArgsConstructor
public class HostelRoom {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "id")
    private Long id;

    /** Name of the hostel building, e.g. "Bhaskara". */
    @Column(name = "name", nullable = false, length = 50)
    private String name;

    @Column(name = "floor", nullable = false)
    private Integer floor;

    @Column(name = "room_number", nullable = false, length = 10)
    private String roomNumber;

    @OneToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "student_id")
    private Student student;

    public boolean isAvailable() {
        return student == null;
    }
}
