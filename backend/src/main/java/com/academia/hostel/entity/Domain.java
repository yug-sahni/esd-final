package com.academia.hostel.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

/** Academic programme of a student (M.Tech CSE, iM.Tech ECE, ...). Table: domains. */
@Entity
@Table(name = "domains")
@Getter
@Setter
@NoArgsConstructor
public class Domain {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "domain_id")
    private Long id;

    @Column(name = "program", nullable = false, length = 50)
    private String program;

    @Column(name = "batch", nullable = false)
    private Integer batch;

    @Column(name = "capacity", nullable = false)
    private Integer capacity;

    @Column(name = "qualification", length = 100)
    private String qualification;
}
