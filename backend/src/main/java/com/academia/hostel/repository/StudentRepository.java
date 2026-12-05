package com.academia.hostel.repository;

import com.academia.hostel.entity.Student;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;
import java.util.Optional;

public interface StudentRepository extends JpaRepository<Student, Long> {

    @EntityGraph(attributePaths = "domain")
    Optional<Student> findByEmailIgnoreCase(String email);

    @EntityGraph(attributePaths = "domain")
    Optional<Student> findWithDomainById(Long id);

    /** Students who do not currently hold any hostel room (candidates for allocation). */
    @Query("""
            select s from Student s join fetch s.domain
            where not exists (select h.id from HostelRoom h where h.student = s)
            order by s.rollNumber
            """)
    List<Student> findStudentsWithoutRoom();
}
