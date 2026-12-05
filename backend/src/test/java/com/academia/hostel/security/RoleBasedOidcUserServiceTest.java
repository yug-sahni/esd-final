package com.academia.hostel.security;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/** RBAC: the role is derived from our database, not from Google. */
@SpringBootTest
class RoleBasedOidcUserServiceTest {

    @Autowired
    private RoleBasedOidcUserService service;

    @Test
    void estateEmployeeIsAdmin() {
        assertThat(service.resolveRole("ESTATE@test.com")).isEqualTo(Role.ADMIN);
    }

    @Test
    void registeredStudentIsStudent() {
        assertThat(service.resolveRole("bob@test.com")).isEqualTo(Role.STUDENT);
    }

    @Test
    void employeeOfOtherDepartmentIsRejected() {
        assertThatThrownBy(() -> service.resolveRole("accounts@test.com"))
                .isInstanceOf(OAuth2AuthenticationException.class)
                .hasMessageContaining("Estate department");
    }

    @Test
    void unknownAccountIsRejected() {
        assertThatThrownBy(() -> service.resolveRole("stranger@gmail.com"))
                .isInstanceOf(OAuth2AuthenticationException.class)
                .hasMessageContaining("not registered");
    }
}
