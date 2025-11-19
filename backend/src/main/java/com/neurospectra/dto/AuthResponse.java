package com.neurospectra.dto;

public class AuthResponse {
    private String token;
    private String message;
    private Long userId;
    private String email;
    private String username;
    private String fullName;
    private String role;
    
    public AuthResponse(String token, String message, Long userId, String email, 
                       String username, String fullName, String role) {
        this.token = token;
        this.message = message;
        this.userId = userId;
        this.email = email;
        this.username = username;
        this.fullName = fullName;
        this.role = role;
    }
    
    // Getters and Setters
    public String getToken() { return token; }
    public void setToken(String token) { this.token = token; }
    
    public String getMessage() { return message; }
    public void setMessage(String message) { this.message = message; }
    
    public Long getUserId() { return userId; }
    public void setUserId(Long userId) { this.userId = userId; }
    
    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }
    
    public String getUsername() { return username; }
    public void setUsername(String username) { this.username = username; }
    
    public String getFullName() { return fullName; }
    public void setFullName(String fullName) { this.fullName = fullName; }
    
    public String getRole() { return role; }
    public void setRole(String role) { this.role = role; }
}