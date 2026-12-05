package com.academia.hostel.config;

import com.academia.hostel.security.JsonSecurityHandlers;
import com.academia.hostel.security.Role;
import com.academia.hostel.security.RoleBasedOidcUserService;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpStatus;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.core.Authentication;
import org.springframework.security.oauth2.core.OAuth2AuthenticationException;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.logout.HttpStatusReturningLogoutSuccessHandler;
import org.springframework.security.web.csrf.CookieCsrfTokenRepository;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.security.web.csrf.CsrfTokenRequestAttributeHandler;
import org.springframework.security.web.util.matcher.AntPathRequestMatcher;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;

/**
 * Security / RBAC configuration.
 * <ul>
 *   <li>Login: Google OAuth 2.0 (OpenID Connect), role decided by {@link RoleBasedOidcUserService}</li>
 *   <li>/api/rooms/**, /api/students/** : ADMIN (Estate employee)</li>
 *   <li>/api/student/**                 : STUDENT</li>
 *   <li>/api/auth/me                    : any logged-in user</li>
 * </ul>
 */
@Configuration
@EnableWebSecurity
public class SecurityConfig {

    @Value("${app.frontend-url}")
    private String frontendUrl;

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http,
                                                   RoleBasedOidcUserService oidcUserService,
                                                   JsonSecurityHandlers jsonHandlers) throws Exception {
        http
                .cors(cors -> cors.configurationSource(corsConfigurationSource()))
                // Session cookie auth => CSRF protection. The SPA reads XSRF-TOKEN and sends X-XSRF-TOKEN.
                .csrf(csrf -> csrf
                        .csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse())
                        .csrfTokenRequestHandler(new CsrfTokenRequestAttributeHandler()))
                .addFilterAfter(new CsrfCookieFilter(), org.springframework.security.web.csrf.CsrfFilter.class)

                .authorizeHttpRequests(auth -> auth
                        .requestMatchers("/api/rooms/**", "/api/students/**").hasRole(Role.ADMIN.name())
                        .requestMatchers("/api/student/**").hasRole(Role.STUDENT.name())
                        .requestMatchers("/api/**").authenticated()
                        .anyRequest().permitAll())

                .exceptionHandling(ex -> ex
                        .defaultAuthenticationEntryPointFor(jsonHandlers.unauthorized(),
                                new AntPathRequestMatcher("/api/**"))
                        .accessDeniedHandler(jsonHandlers.forbidden()))

                .oauth2Login(oauth -> oauth
                        .userInfoEndpoint(userInfo -> userInfo.oidcUserService(oidcUserService))
                        .successHandler(this::onLoginSuccess)
                        .failureHandler((request, response, ex) -> onLoginFailure(response, ex)))

                .logout(logout -> logout
                        .logoutUrl("/api/auth/logout")
                        .invalidateHttpSession(true)
                        .deleteCookies("JSESSIONID")
                        .logoutSuccessHandler(new HttpStatusReturningLogoutSuccessHandler(HttpStatus.OK)));

        return http.build();
    }

    /** After Google login send each role to its own home page in the React app. */
    private void onLoginSuccess(HttpServletRequest request, HttpServletResponse response, Authentication auth)
            throws IOException {
        boolean admin = auth.getAuthorities().stream()
                .anyMatch(a -> a.getAuthority().equals(Role.ADMIN.authority()));
        response.sendRedirect(frontendUrl + (admin ? "/admin/rooms" : "/student"));
    }

    /** Unregistered / non-estate accounts go back to the login page with the reason. */
    private void onLoginFailure(HttpServletResponse response, Exception ex) throws IOException {
        String message = ex instanceof OAuth2AuthenticationException oauthEx
                && oauthEx.getError().getDescription() != null
                ? oauthEx.getError().getDescription()
                : "Google login failed. Please try again.";
        response.sendRedirect(frontendUrl + "/login?error=" + URLEncoder.encode(message, StandardCharsets.UTF_8));
    }

    @Bean
    public CorsConfigurationSource corsConfigurationSource() {
        CorsConfiguration config = new CorsConfiguration();
        config.setAllowedOrigins(List.of(frontendUrl));
        config.setAllowedMethods(List.of("GET", "POST", "PUT", "DELETE", "OPTIONS"));
        config.setAllowedHeaders(List.of("Content-Type", "X-XSRF-TOKEN"));
        config.setAllowCredentials(true);
        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/api/**", config);
        return source;
    }

    /** Forces the CSRF token to be generated so the XSRF-TOKEN cookie is always sent to the SPA. */
    static final class CsrfCookieFilter extends OncePerRequestFilter {
        @Override
        protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain)
                throws ServletException, IOException {
            CsrfToken token = (CsrfToken) request.getAttribute(CsrfToken.class.getName());
            if (token != null) {
                token.getToken();
            }
            chain.doFilter(request, response);
        }
    }
}
