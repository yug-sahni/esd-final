package com.academia.hostel.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

/** University department (Estate, Admin, Accounts, ...). Table: departments. */
@Entity
@Table(name = "departments")
@Getter
@Setter
@NoArgsConstructor
public class Department {

    /** Name of the department whose employees administer hostel rooms. */
    public static final String ESTATE = "Estate";

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "department_id")
    private Long id;

    @Column(name = "name", nullable = false, unique = true, length = 50)
    private String name;

    @Column(name = "capacity", nullable = false)
    private Integer capacity;
}
