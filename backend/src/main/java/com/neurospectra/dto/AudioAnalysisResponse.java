package com.neurospectra.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.util.List;
import java.util.Map;

// ============ AudioAnalysisResponse.java ============
@Data
@NoArgsConstructor
@AllArgsConstructor
public class AudioAnalysisResponse {
    private Long analysisId;
    private Double voiceToneScore;
    private Double speechRhythmScore;
    private Double prosodyScore;
    private Double overallScore;
    private String summary;
    private List<String> recommendations;
    private Map<String, Object> analysisData;
    private Map<String, Object> detailedAnalysis;
}

@Data
@NoArgsConstructor
@AllArgsConstructor
class AudioAnalysisRequest {
    private Long childId;
    private String sessionId;
    private String fileName;
}