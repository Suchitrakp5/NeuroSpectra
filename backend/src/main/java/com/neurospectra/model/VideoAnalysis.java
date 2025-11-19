package com.neurospectra.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDateTime;

@Entity
@Table(name = "video_analysis")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class VideoAnalysis {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false)
    private String patientName;
    
    @Column(nullable = false)
    private String videoFileName;
    
    @Column(nullable = false)
    private String videoFilePath;
    
    @Column(nullable = false)
    private LocalDateTime uploadedAt;
    
    @Column(nullable = false)
    private String analysisStatus; // PENDING, PROCESSING, COMPLETED, FAILED
    
    @Column(columnDefinition = "TEXT")
    private String analysisResults;
    
    private Double eyeContactScore;
    private String emotionInterpretation;
    private Integer repetitiveMotionScore;
    private String riskLevel;
    private Double riskScore;
    
    private LocalDateTime analyzedAt;
    
    @Column(columnDefinition = "TEXT")
    private String errorMessage;
}
