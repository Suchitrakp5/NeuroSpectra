package com.neurospectra.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.neurospectra.dto.AudioAnalysisResponse;
import com.neurospectra.model.AudioAnalysis;
import com.neurospectra.repository.AudioAnalysisRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.stream.Collectors;

@Service
@Slf4j
@RequiredArgsConstructor
public class AudioAnalysisService {
    
    private final AudioAnalysisRepository repository;
    private final ObjectMapper objectMapper;
    
    @Transactional
    public AudioAnalysisResponse saveAnalysis(Long childId, String sessionId, 
                                             String fileName, AudioAnalysisResponse mlResult) {
        log.info("Saving audio analysis for child: {}, session: {}", childId, sessionId);
        
        AudioAnalysis analysis = new AudioAnalysis();
        analysis.setChildId(childId);
        analysis.setSessionId(sessionId);
        analysis.setFileName(fileName);
        analysis.setVoiceToneScore(mlResult.getVoiceToneScore());
        analysis.setSpeechRhythmScore(mlResult.getSpeechRhythmScore());
        analysis.setProsodyScore(mlResult.getProsodyScore());
        analysis.setOverallScore(mlResult.getOverallScore());
        analysis.setSummary(mlResult.getSummary());
        analysis.setRecommendations(mlResult.getRecommendations());
        
        // Serialize detailed features to JSON
        try {
            Map<String, Object> detailedData = new HashMap<>();
            if (mlResult.getDetailedAnalysis() != null) {
                detailedData.put("features", mlResult.getDetailedAnalysis());
            }
            if (mlResult.getAnalysisData() != null) {
                detailedData.put("analysis", mlResult.getAnalysisData());
            }
            analysis.setAnalysisData(objectMapper.writeValueAsString(detailedData));
        } catch (JsonProcessingException e) {
            log.error("Error serializing analysis data", e);
            analysis.setAnalysisData("{}");
        }
        
        AudioAnalysis saved = repository.save(analysis);
        log.info("Audio analysis saved with ID: {}", saved.getId());
        
        return mapToResponse(saved);
    }
    
    @Transactional(readOnly = true)
    public AudioAnalysisResponse getAnalysisById(Long id) {
        log.info("Fetching audio analysis by ID: {}", id);
        AudioAnalysis analysis = repository.findById(id)
            .orElseThrow(() -> new RuntimeException("Analysis not found with id: " + id));
        return mapToResponse(analysis);
    }
    
    @Transactional(readOnly = true)
    public List<AudioAnalysisResponse> getAnalysesByChildId(Long childId) {
        log.info("Fetching audio analyses for child: {}", childId);
        return repository.findByChildIdOrderByCreatedAtDesc(childId)
            .stream()
            .map(this::mapToResponse)
            .collect(Collectors.toList());
    }
    
    @Transactional(readOnly = true)
    public AudioAnalysisResponse getAnalysisBySessionId(String sessionId) {
        log.info("Fetching audio analysis by session: {}", sessionId);
        AudioAnalysis analysis = repository.findBySessionId(sessionId)
            .orElseThrow(() -> new RuntimeException("Analysis not found for session: " + sessionId));
        return mapToResponse(analysis);
    }
    
    @Transactional(readOnly = true)
    public List<AudioAnalysisResponse> getRecentAnalyses() {
        log.info("Fetching recent audio analyses");
        return repository.findTop10ByOrderByCreatedAtDesc()
            .stream()
            .map(this::mapToResponse)
            .collect(Collectors.toList());
    }
    
    private AudioAnalysisResponse mapToResponse(AudioAnalysis analysis) {
        AudioAnalysisResponse response = new AudioAnalysisResponse();
        response.setAnalysisId(analysis.getId());
        response.setVoiceToneScore(analysis.getVoiceToneScore());
        response.setSpeechRhythmScore(analysis.getSpeechRhythmScore());
        response.setProsodyScore(analysis.getProsodyScore());
        response.setOverallScore(analysis.getOverallScore());
        response.setSummary(analysis.getSummary());
        response.setRecommendations(analysis.getRecommendations());
        
        // Deserialize analysisData from JSON string
        try {
            if (analysis.getAnalysisData() != null && !analysis.getAnalysisData().isEmpty()) {
                Map<String, Object> dataMap = objectMapper.readValue(
                    analysis.getAnalysisData(),
                    new TypeReference<Map<String, Object>>() {}
                );
                response.setAnalysisData(dataMap);
                response.setDetailedAnalysis(dataMap);
            } else {
                response.setAnalysisData(new HashMap<>());
                response.setDetailedAnalysis(new HashMap<>());
            }
        } catch (JsonProcessingException e) {
            log.error("Error deserializing analysis data for ID: {}", analysis.getId(), e);
            response.setAnalysisData(new HashMap<>());
            response.setDetailedAnalysis(new HashMap<>());
        }
        
        return response;
    }
}