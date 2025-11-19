package com.neurospectra.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.neurospectra.dto.VideoAnalysisResponse;
import com.neurospectra.model.VideoAnalysis;
import com.neurospectra.repository.VideoAnalysisRepository;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.*;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;

@Service
@Slf4j
public class VideoAnalysisService {
    
    private final VideoAnalysisRepository repository;
    private final ObjectMapper objectMapper;
    
    @Value("${ml.service.python.path}")
    private String pythonPath;
    
    @Value("${ml.service.script.path}")
    private String scriptPath;
    
    @Value("${ml.service.upload.dir}")
    private String uploadDir;
    
    public VideoAnalysisService(VideoAnalysisRepository repository, ObjectMapper objectMapper) {
        this.repository = repository;
        this.objectMapper = objectMapper;
    }
    
    /**
     * Upload video and initiate analysis
     */
    public VideoAnalysis uploadAndAnalyze(String patientName, MultipartFile videoFile) throws IOException {
        // Validate file
        if (videoFile.isEmpty()) {
            throw new IllegalArgumentException("Video file is empty");
        }
        
        String contentType = videoFile.getContentType();
        if (contentType == null || !contentType.startsWith("video/")) {
            throw new IllegalArgumentException("Invalid file type. Only video files are allowed.");
        }
        
        // Create upload directory if not exists
        Path uploadPath = Paths.get(uploadDir);
        if (!Files.exists(uploadPath)) {
            Files.createDirectories(uploadPath);
        }
        
        // Generate unique filename
        String originalFilename = videoFile.getOriginalFilename();
        String extension = originalFilename != null ? 
            originalFilename.substring(originalFilename.lastIndexOf(".")) : ".mp4";
        String uniqueFilename = UUID.randomUUID().toString() + extension;
        
        // Save file
        Path filePath = uploadPath.resolve(uniqueFilename);
        videoFile.transferTo(filePath.toFile());
        
        log.info("Video uploaded successfully: {}", uniqueFilename);
        
        // Create database record
        VideoAnalysis analysis = new VideoAnalysis();
        analysis.setPatientName(patientName);
        analysis.setVideoFileName(originalFilename);
        analysis.setVideoFilePath(filePath.toString());
        analysis.setUploadedAt(LocalDateTime.now());
        analysis.setAnalysisStatus("PENDING");
        
        analysis = repository.save(analysis);
        
        // Start async analysis
        final Long analysisId = analysis.getId();
        CompletableFuture.runAsync(() -> performAnalysis(analysisId));
        
        return analysis;
    }
    
    /**
     * Perform ML analysis by calling Python script
     */
    private void performAnalysis(Long analysisId) {
        VideoAnalysis analysis = repository.findById(analysisId)
            .orElseThrow(() -> new RuntimeException("Analysis not found"));
        
        try {
            // Update status
            analysis.setAnalysisStatus("PROCESSING");
            repository.save(analysis);
            
            log.info("Starting analysis for video: {}", analysis.getVideoFileName());
            
            // Call Python script
            ProcessBuilder processBuilder = new ProcessBuilder(
                pythonPath,
                scriptPath,
                analysis.getVideoFilePath()
            );
            
            processBuilder.redirectErrorStream(true);
            Process process = processBuilder.start();
            
            // Read output
            BufferedReader reader = new BufferedReader(
                new InputStreamReader(process.getInputStream())
            );
            
            StringBuilder output = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                output.append(line).append("\n");
                log.debug("Python output: {}", line);
            }
            
            int exitCode = process.waitFor();
            
            if (exitCode == 0) {
                // Parse JSON results
                String jsonResult = extractJsonFromOutput(output.toString());
                
                // Update database with results
                updateAnalysisResults(analysis, jsonResult);
                
                log.info("Analysis completed successfully for: {}", analysis.getVideoFileName());
            } else {
                throw new RuntimeException("Python script failed with exit code: " + exitCode);
            }
            
        } catch (Exception e) {
            log.error("Error during analysis: ", e);
            analysis.setAnalysisStatus("FAILED");
            analysis.setErrorMessage(e.getMessage());
            repository.save(analysis);
        }
    }
    
    /**
     * Extract JSON from Python script output
     */
    private String extractJsonFromOutput(String output) {
        // Find JSON in output (starts with { and ends with })
        int startIndex = output.indexOf("{");
        int endIndex = output.lastIndexOf("}") + 1;
        
        if (startIndex != -1 && endIndex > startIndex) {
            return output.substring(startIndex, endIndex);
        }
        
        throw new RuntimeException("No valid JSON found in Python output");
    }
    
    /**
     * Update analysis results in database
     */
    private void updateAnalysisResults(VideoAnalysis analysis, String jsonResult) throws IOException {
        // Parse JSON
        VideoAnalysisResponse resultDTO = objectMapper.readValue(jsonResult, VideoAnalysisResponse.class);
        
        // Update entity
        analysis.setAnalysisStatus("COMPLETED");
        analysis.setAnalysisResults(jsonResult);
        analysis.setAnalyzedAt(LocalDateTime.now());
        
        // Extract key metrics
        if (resultDTO.getEyeContact() != null) {
            analysis.setEyeContactScore(resultDTO.getEyeContact().getScore());
        }
        
        if (resultDTO.getEmotionalExpression() != null) {
            analysis.setEmotionInterpretation(resultDTO.getEmotionalExpression().getInterpretation());
        }
        
        if (resultDTO.getMovementPatterns() != null) {
            analysis.setRepetitiveMotionScore(resultDTO.getMovementPatterns().getRepetitiveMotionScore());
        }
        
        if (resultDTO.getAutismIndicators() != null) {
            analysis.setRiskLevel(resultDTO.getAutismIndicators().getRiskLevel());
            analysis.setRiskScore(resultDTO.getAutismIndicators().getRiskScore());
        }
        
        repository.save(analysis);
    }
    
    /**
     * Get analysis by ID
     */
    public VideoAnalysisResponse getAnalysisById(Long id) throws IOException {
        VideoAnalysis analysis = repository.findById(id)
            .orElseThrow(() -> new RuntimeException("Analysis not found with id: " + id));
        
        if ("COMPLETED".equals(analysis.getAnalysisStatus()) && analysis.getAnalysisResults() != null) {
            VideoAnalysisResponse dto = objectMapper.readValue(
                analysis.getAnalysisResults(), 
                VideoAnalysisResponse.class
            );
            dto.setAnalysisId(analysis.getId());
            dto.setPatientName(analysis.getPatientName());
            dto.setVideoFileName(analysis.getVideoFileName());
            dto.setAnalysisStatus(analysis.getAnalysisStatus());
            return dto;
        }
        
        // Return partial result if not completed
        VideoAnalysisResponse dto = new VideoAnalysisResponse();
        dto.setAnalysisId(analysis.getId());
        dto.setPatientName(analysis.getPatientName());
        dto.setVideoFileName(analysis.getVideoFileName());
        dto.setAnalysisStatus(analysis.getAnalysisStatus());
        return dto;
    }
    
    /**
     * Get all analyses for a patient
     */
    public List<VideoAnalysis> getAnalysesByPatient(String patientName) {
        return repository.findByPatientName(patientName);
    }
    
    /**
     * Get all analyses
     */
    public List<VideoAnalysis> getAllAnalyses() {
        return repository.findAll();
    }
    
    /**
     * Delete analysis
     */
    public void deleteAnalysis(Long id) throws IOException {
        VideoAnalysis analysis = repository.findById(id)
            .orElseThrow(() -> new RuntimeException("Analysis not found"));
        
        // Delete video file
        Path videoPath = Paths.get(analysis.getVideoFilePath());
        if (Files.exists(videoPath)) {
            Files.delete(videoPath);
        }
        
        // Delete from database
        repository.delete(analysis);
        log.info("Deleted analysis: {}", id);
    }
}