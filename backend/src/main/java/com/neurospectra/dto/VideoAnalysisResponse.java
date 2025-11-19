package com.neurospectra.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.util.Map;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class VideoAnalysisResponse {
    private Long analysisId;
    private String patientName;
    private String videoFileName;
    private String analysisStatus;
    private AnalysisSummary analysisSummary;
    private EyeContactData eyeContact;
    private EmotionalExpression emotionalExpression;
    private MovementPatterns movementPatterns;
    private AutismIndicators autismIndicators;
    private String timestamp;
    
    // Inner classes MUST be public static for Jackson and external access
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class AnalysisSummary {
        private Integer totalFramesAnalyzed;
        private Double faceDetectionRate;
        private Integer framesWithFaces;
        private Integer framesWithoutFaces;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class EyeContactData {
        private Double score;
        private Integer framesWithEyeContact;
        private String interpretation;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class EmotionalExpression {
        private Map<String, Integer> emotionsDetected;
        private Map<String, Double> emotionDistribution;
        private Double emotionVariability;
        private String interpretation;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class MovementPatterns {
        private Double headMovementVariance;
        private Integer repetitiveMotionScore;
        private Double averageMotionIntensity;
        private String interpretation;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class AutismIndicators {
        private Map<String, Boolean> riskFactors;
        private Double riskScore;
        private String riskLevel;
        private String note;
    }
}