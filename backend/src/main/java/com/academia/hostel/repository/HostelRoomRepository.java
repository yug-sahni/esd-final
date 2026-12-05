package com.academia.hostel.repository;

import com.academia.hostel.entity.HostelRoom;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import jakarta.persistence.LockModeType;

import java.util.List;
import java.util.Optional;

public interface HostelRoomRepository extends JpaRepository<HostelRoom, Long>, JpaSpecificationExecutor<HostelRoom> {

    /** Filtered room list; student + domain are fetched in the same query (no N+1). */
    @Override
    @EntityGraph(attributePaths = {"student", "student.domain"})
    List<HostelRoom> findAll(Specification<HostelRoom> spec, Sort sort);

    @EntityGraph(attributePaths = {"student", "student.domain"})
    Optional<HostelRoom> findWithStudentById(Long id);

    @EntityGraph(attributePaths = {"student", "student.domain"})
    Optional<HostelRoom> findByStudentId(Long studentId);

    /**
     * Loads a room and locks its row until the transaction ends (SELECT ... FOR UPDATE),
     * so two estate employees cannot change the same room at the same time.
     */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select h from HostelRoom h where h.id = :id")
    Optional<HostelRoom> findByIdForUpdate(@Param("id") Long id);

    boolean existsByStudentId(Long studentId);

    @Query("select distinct h.name from HostelRoom h order by h.name")
    List<String> findDistinctHostelNames();

    @Query("select distinct h.floor from HostelRoom h order by h.floor")
    List<Integer> findDistinctFloors();

    long countByStudentIsNull();
}
