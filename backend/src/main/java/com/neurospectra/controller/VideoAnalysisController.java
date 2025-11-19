package com.neurospectra.controller;

import com.neurospectra.dto.VideoAnalysisResponse;
import com.neurospectra.model.VideoAnalysis;
import com.neurospectra.service.VideoAnalysisService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/video")
@CrossOrigin(origins = "${cors.allowed.origins}")
@Slf4j
public class VideoAnalysisController {
    
    private final VideoAnalysisService service;
    
    public VideoAnalysisController(VideoAnalysisService service) {
        this.service = service;
    }
    
    /**
     * Upload video and start analysis
     * POST /api/autism-detection/upload
     */
    @PostMapping("/upload")
    public ResponseEntity<?> uploadVideo(
            @RequestParam("patientName") String patientName,
            @RequestParam("video") MultipartFile videoFile) {
        
        try {
            log.info("Received video upload request for patient: {}", patientName);
            
            VideoAnalysis analysis = service.uploadAndAnalyze(patientName, videoFile);
            
            Map<String, Object> response = new HashMap<>();
            response.put("success", true);
            response.put("message", "Video uploaded successfully. Analysis started.");
            response.put("analysisId", analysis.getId());
            response.put("status", analysis.getAnalysisStatus());
            
            return ResponseEntity.ok(response);
            
        } catch (Exception e) {
            log.error("Error uploading video: ", e);
            
            Map<String, Object> errorResponse = new HashMap<>();
            errorResponse.put("success", false);
            errorResponse.put("message", "Error uploading video: " + e.getMessage());
            
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(errorResponse);
        }
    }
    
    /**
     * Get analysis status and results
     * GET /api/autism-detection/analysis/{id}
     */
    @GetMapping("/analysis/{id}")
    public ResponseEntity<?> getAnalysis(@PathVariable Long id) {
        try {
            VideoAnalysisResponse result = service.getAnalysisById(id);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            log.error("Error retrieving analysis: ", e);
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                .body(Map.of("error", e.getMessage()));
        }
    }
    
    /**
     * Get all analyses for a patient
     * GET /api/autism-detection/patient/{patientName}
     */
    @GetMapping("/patient/{patientName}")
    public ResponseEntity<List<VideoAnalysis>> getPatientAnalyses(
            @PathVariable String patientName) {
        
        List<VideoAnalysis> analyses = service.getAnalysesByPatient(patientName);
        return ResponseEntity.ok(analyses);
    }
    
    /**
     * Get all analyses
     * GET /api/autism-detection/analyses
     */
    @GetMapping("/analyses")
    public ResponseEntity<List<VideoAnalysis>> getAllAnalyses() {
        List<VideoAnalysis> analyses = service.getAllAnalyses();
        return ResponseEntity.ok(analyses);
    }
    
    /**
     * Delete analysis
     * DELETE /api/autism-detection/analysis/{id}
     */
    @DeleteMapping("/analysis/{id}")
    public ResponseEntity<?> deleteAnalysis(@PathVariable Long id) {
        try {
            service.deleteAnalysis(id);
            return ResponseEntity.ok(Map.of(
                "success", true,
                "message", "Analysis deleted successfully"
            ));
        } catch (Exception e) {
            log.error("Error deleting analysis: ", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(Map.of("error", e.getMessage()));
        }
    }
    
    /**
     * Health check endpoint
     * GET /api/autism-detection/health
     */
    @GetMapping("/health")
    public ResponseEntity<Map<String, String>> healthCheck() {
        return ResponseEntity.ok(Map.of(
            "status", "UP",
            "service", "NeuroSpectra ML Service"
        ));
    }
}