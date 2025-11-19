package com.neurospectra.service;
import com.neurospectra.dto.ForgotPasswordRequest;
import com.neurospectra.dto.MessageResponse;
import com.neurospectra.dto.ResetPasswordRequest;
import com.neurospectra.model.PasswordResetToken;
import com.neurospectra.model.User;
import com.neurospectra.repository.PasswordResetTokenRepository;
import com.neurospectra.repository.UserRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.UUID;

@Service
public class PasswordResetService {
    
    @Autowired
    private UserRepository userRepository;
    
    @Autowired
    private PasswordResetTokenRepository tokenRepository;
    
    @Autowired
    private PasswordEncoder passwordEncoder;
    
    // You can inject EmailService here if you want to send emails
    // @Autowired
    // private EmailService emailService;
    
    @Transactional
    public MessageResponse requestPasswordReset(ForgotPasswordRequest request) {
        User user = userRepository.findByEmail(request.getEmail())
            .orElseThrow(() -> new RuntimeException("No account found with this email"));
        
        // Delete any existing tokens for this user
        tokenRepository.deleteByUser(user);
        
        // Generate new token
        String token = UUID.randomUUID().toString();
        
        // Create password reset token (valid for 1 hour)
        PasswordResetToken resetToken = new PasswordResetToken();
        resetToken.setToken(token);
        resetToken.setUser(user);
        resetToken.setExpiryDate(LocalDateTime.now().plusHours(1));
        resetToken.setUsed(false);
        
        tokenRepository.save(resetToken);
        
        // In production, send email with reset link
        // emailService.sendPasswordResetEmail(user.getEmail(), token);
        
        // For development, we'll return the token in response
        // In production, just return success message
        return new MessageResponse("Password reset instructions sent to your email. Token: " + token);
    }
    
    @Transactional
    public MessageResponse resetPassword(ResetPasswordRequest request) {
        PasswordResetToken resetToken = tokenRepository.findByToken(request.getToken())
            .orElseThrow(() -> new RuntimeException("Invalid or expired reset token"));
        
        if (resetToken.isUsed()) {
            throw new RuntimeException("This reset token has already been used");
        }
        
        if (resetToken.isExpired()) {
            throw new RuntimeException("This reset token has expired");
        }
        
        // Update user password
        User user = resetToken.getUser();
        user.setPassword(passwordEncoder.encode(request.getNewPassword()));
        userRepository.save(user);
        
        // Mark token as used
        resetToken.setUsed(true);
        tokenRepository.save(resetToken);
        
        return new MessageResponse("Password has been reset successfully");
    }
    
    public MessageResponse validateToken(String token) {
        PasswordResetToken resetToken = tokenRepository.findByToken(token)
            .orElseThrow(() -> new RuntimeException("Invalid reset token"));
        
        if (resetToken.isUsed()) {
            throw new RuntimeException("This reset token has already been used");
        }
        
        if (resetToken.isExpired()) {
            throw new RuntimeException("This reset token has expired");
        }
        
        return new MessageResponse("Token is valid");
    }
}