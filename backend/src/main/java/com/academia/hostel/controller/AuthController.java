package com.academia.hostel.controller;

import com.academia.hostel.dto.CurrentUserResponse;
import com.academia.hostel.security.Role;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Who is logged in? Used by the React app to decide which pages to show. */
@RestController
@RequestMapping("/api/auth")
public class AuthController {

    @GetMapping("/me")
    public CurrentUserResponse me(@AuthenticationPrincipal OidcUser user) {
        String role = user.getAuthorities().stream()
                .map(a -> a.getAuthority().replace("ROLE_", ""))
                .filter(r -> r.equals(Role.ADMIN.name()) || r.equals(Role.STUDENT.name()))
                .findFirst()
                .orElse("UNKNOWN");
        return new CurrentUserResponse(user.getEmail(), user.getFullName(), user.getPicture(), role);
    }
}
