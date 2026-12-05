package com.academia.hostel.security;

import com.academia.hostel.entity.Employee;
import com.academia.hostel.repository.EmployeeRepository;
import com.academia.hostel.repository.StudentRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.client.oidc.userinfo.OidcUserRequest;
import org.springframework.security.oauth2.client.oidc.userinfo.OidcUserService;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;
import org.springframework.security.oauth2.core.OAuth2Error;
import org.springframework.security.oauth2.core.oidc.user.DefaultOidcUser;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Optional;

/**
 * Runs after Google has authenticated the user. Decides the application role (RBAC)
 * from our own database using the verified Google e-mail:
 * <ul>
 *   <li>employee of the Estate department -> ROLE_ADMIN</li>
 *   <li>registered student                -> ROLE_STUDENT</li>
 *   <li>anybody else                      -> login rejected</li>
 * </ul>
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class RoleBasedOidcUserService extends OidcUserService {

    private final EmployeeRepository employeeRepository;
    private final StudentRepository studentRepository;

    @Override
    @Transactional(readOnly = true)
    public OidcUser loadUser(OidcUserRequest userRequest) throws OAuth2AuthenticationException {
        OidcUser googleUser = super.loadUser(userRequest);
        String email = googleUser.getEmail();

        if (email == null || !Boolean.TRUE.equals(googleUser.getEmailVerified())) {
            throw reject("unverified_email", "Your Google account e-mail is not verified.");
        }

        Role role = resolveRole(email);
        log.info("Login: {} as {}", email, role);
        return new DefaultOidcUser(List.of(new SimpleGrantedAuthority(role.authority())),
                googleUser.getIdToken(), googleUser.getUserInfo(), "email");
    }

    Role resolveRole(String email) {
        Optional<Employee> employee = employeeRepository.findByEmailIgnoreCase(email);
        if (employee.isPresent()) {
            if (employee.get().isEstateEmployee()) {
                return Role.ADMIN;
            }
            throw reject("not_estate_employee",
                    "Only employees of the Estate department can manage hostel rooms.");
        }
        if (studentRepository.findByEmailIgnoreCase(email).isPresent()) {
            return Role.STUDENT;
        }
        throw reject("unregistered", "The account " + email + " is not registered in the Academic ERP.");
    }

    private static OAuth2AuthenticationException reject(String code, String message) {
        return new OAuth2AuthenticationException(new OAuth2Error(code, message, null), message);
    }
}
