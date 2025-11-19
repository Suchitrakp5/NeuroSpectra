package com.neurospectra.model;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

// CORRECT IMPORTS FOR SPRING BOOT 3.x (Jakarta)
import jakarta.persistence.*;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "audio_analysis")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class AudioAnalysis {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(name = "child_id")
    private Long childId;
    
    @Column(name = "session_id", length = 100)
    private String sessionId;
    
    @Column(name = "file_name", length = 500)
    private String fileName;
    
    @Column(name = "voice_tone_score")
    private Double voiceToneScore;
    
    @Column(name = "speech_rhythm_score")
    private Double speechRhythmScore;
    
    @Column(name = "prosody_score")
    private Double prosodyScore;
    
    @Column(name = "overall_score")
    private Double overallScore;
    
    @Column(name = "summary", columnDefinition = "TEXT")
    private String summary;
    
    @ElementCollection
    @CollectionTable(
        name = "audio_recommendations", 
        joinColumns = @JoinColumn(name = "analysis_id")
    )
    @Column(name = "recommendation", length = 1000)
    private List<String> recommendations = new ArrayList<>();
    
    @Column(name = "analysis_data", columnDefinition = "TEXT")
    private String analysisData; // Store as JSON string
    
    @Column(name = "created_at")
    private LocalDateTime createdAt;
    
    @Column(name = "updated_at")
    private LocalDateTime updatedAt;
    
    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        updatedAt = LocalDateTime.now();
    }
    
    @PreUpdate
    protected void onUpdate() {
        updatedAt = LocalDateTime.now();
    }
}