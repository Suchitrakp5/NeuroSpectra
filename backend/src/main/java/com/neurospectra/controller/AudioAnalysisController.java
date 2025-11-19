package com.neurospectra.controller;

import com.neurospectra.dto.AudioAnalysisResponse;
import com.neurospectra.service.AudioAnalysisService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.client.RestTemplate;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import java.util.List;

@RestController
@RequestMapping("/api/audio")
@RequiredArgsConstructor
@Slf4j
@CrossOrigin(origins = "*")
public class AudioAnalysisController {
    
    private final AudioAnalysisService audioAnalysisService;
    private final RestTemplate restTemplate = new RestTemplate();
    private static final String ML_SERVICE_URL = "http://localhost:5000/api/audio/analyze";
    
    @PostMapping(value = "/analyze", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<AudioAnalysisResponse> analyzeAudio(
            @RequestParam(value = "childId", required = false, defaultValue = "1") Long childId,
            @RequestParam(value = "sessionId", required = false) String sessionId,
            @RequestParam("audio") MultipartFile audioFile) {
        
        log.info("Received audio analysis request, file: {}", audioFile.getOriginalFilename());
        
        if (audioFile.isEmpty()) {
            return ResponseEntity.badRequest().build();
        }
        
        try {
            // Forward to ML service
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);
            
            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("audio", new ByteArrayResource(audioFile.getBytes()) {
                @Override
                public String getFilename() {
                    return audioFile.getOriginalFilename();
                }
            });
            
            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);
            
            // Call ML service
            ResponseEntity<AudioAnalysisResponse> mlResponse = restTemplate.exchange(
                ML_SERVICE_URL,
                HttpMethod.POST,
                requestEntity,
                AudioAnalysisResponse.class
            );
            
            if (mlResponse.getStatusCode() == HttpStatus.OK && mlResponse.getBody() != null) {
                AudioAnalysisResponse mlResult = mlResponse.getBody();
                
                // Save to database
                if (sessionId == null) {
                    sessionId = "session-" + System.currentTimeMillis();
                }
                
                AudioAnalysisResponse savedResult = audioAnalysisService.saveAnalysis(
                    childId, 
                    sessionId, 
                    audioFile.getOriginalFilename(),
                    mlResult
                );
                
                return ResponseEntity.ok(savedResult);
            }
            
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
            
        } catch (Exception e) {
            log.error("Error processing audio analysis", e);
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }
    
    @GetMapping("/{id}")
    public ResponseEntity<AudioAnalysisResponse> getAnalysisById(@PathVariable Long id) {
        try {
            AudioAnalysisResponse response = audioAnalysisService.getAnalysisById(id);
            return ResponseEntity.ok(response);
        } catch (RuntimeException e) {
            return ResponseEntity.notFound().build();
        }
    }
    
    @GetMapping("/child/{childId}")
    public ResponseEntity<List<AudioAnalysisResponse>> getAnalysesByChild(
            @PathVariable Long childId) {
        List<AudioAnalysisResponse> responses = audioAnalysisService.getAnalysesByChildId(childId);
        return ResponseEntity.ok(responses);
    }
}