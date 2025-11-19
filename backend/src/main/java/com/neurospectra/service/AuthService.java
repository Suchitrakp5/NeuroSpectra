package com.neurospectra.service;

import com.neurospectra.dto.AuthResponse;
import com.neurospectra.dto.LoginRequest;
import com.neurospectra.dto.RegisterRequest;
import com.neurospectra.model.User;
import com.neurospectra.repository.UserRepository;
import com.neurospectra.security.JwtUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

@Service
public class AuthService {
    
    @Autowired
    private UserRepository userRepository;
    
    @Autowired
    private PasswordEncoder passwordEncoder;
    
    @Autowired
    private JwtUtil jwtUtil;
    
    public AuthResponse register(RegisterRequest request) {
        // Check if email already exists
        if (userRepository.existsByEmail(request.getEmail())) {
            throw new RuntimeException("Email already registered");
        }
        
        // Check if username already exists
        if (userRepository.existsByUsername(request.getUsername())) {
            throw new RuntimeException("Username already taken");
        }
        
        // Create new user
        User user = new User();
        user.setEmail(request.getEmail());
        user.setUsername(request.getUsername());
        user.setPasswordHash(passwordEncoder.encode(request.getPassword()));
        user.setFullName(request.getFullName());
        user.setPhone(request.getPhone());
        user.setRole(request.getRole());
        user.setProfessionalCredentials(request.getProfessionalCredentials());
        
        user = userRepository.save(user);
        
        // Generate JWT token
        String token = jwtUtil.generateToken(user.getUsername(), user.getId(), user.getRole().toString());
        
        return new AuthResponse(
            token,
            "Registration successful",
            user.getId(),
            user.getEmail(),
            user.getUsername(),
            user.getFullName(),
            user.getRole().toString()
        );
    }
    
    public AuthResponse login(LoginRequest request) {
        // Find user by email or username
        User user = userRepository.findByEmailOrUsername(
            request.getEmailOrUsername(), 
            request.getEmailOrUsername()
        ).orElseThrow(() -> new RuntimeException("Invalid credentials"));
        
        // Check if user is active
        if (!user.getIsActive()) {
            throw new RuntimeException("Account is deactivated");
        }
        
        // Verify password
        if (!passwordEncoder.matches(request.getPassword(), user.getPasswordHash())) {
            throw new RuntimeException("Invalid credentials");
        }
        
        // Update last login
        user.setLastLogin(LocalDateTime.now());
        userRepository.save(user);
        
        // Generate JWT token
        String token = jwtUtil.generateToken(user.getUsername(), user.getId(), user.getRole().toString());
        
        return new AuthResponse(
            token,
            "Login successful",
            user.getId(),
            user.getEmail(),
            user.getUsername(),
            user.getFullName(),
            user.getRole().toString()
        );
    }
    
    public boolean checkEmailAvailability(String email) {
        return !userRepository.existsByEmail(email);
    }
    
    public boolean checkUsernameAvailability(String username) {
        return !userRepository.existsByUsername(username);
    }
}