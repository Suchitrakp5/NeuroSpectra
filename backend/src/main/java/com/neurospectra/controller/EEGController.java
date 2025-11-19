package com.neurospectra.controller;

import java.io.File;
import java.util.Map;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.FileSystemResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import com.neurospectra.model.EEGResult;
import com.neurospectra.service.EEGService;

@RestController
@RequestMapping("/api/eeg")
@CrossOrigin(origins = "*")
public class EEGController {

    @Autowired
    private EEGService eegService;

    @PostMapping("/upload")
    @SuppressWarnings({"UseSpecificCatch", "CallToPrintStackTrace"})
    public ResponseEntity<?> uploadEEG(@RequestParam("file") MultipartFile file) {
        try {
            String uploadDir = "D:/NeuroSpectra (2)/NeuroSpectra/NeuroSpectra/mlservice/uploads/";
            File uploadFolder = new File(uploadDir);
            if (!uploadFolder.exists()) uploadFolder.mkdirs();

            
            String filename = System.currentTimeMillis() + "_" + file.getOriginalFilename();
            File dest = new File(uploadDir, filename);
            file.transferTo(dest);

            // Call ML service
            RestTemplate restTemplate = new RestTemplate();
            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            body.add("file", new FileSystemResource(dest));

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);
            HttpEntity<MultiValueMap<String,Object>> request = new HttpEntity<>(body, headers);

            ResponseEntity<Map> resp = restTemplate.postForEntity("http://localhost:5000/predict", request, Map.class);
            Map<String,Object> mlResp = resp.getBody();

            // Save to DB
            EEGResult result = new EEGResult();
            result.setFilename(filename);
            result.setPrediction(mlResp.get("prediction").toString());
            result.setConfidence(Double.parseDouble(mlResp.get("confidence").toString()));
            result.setAccuracy(Double.parseDouble(mlResp.get("accuracy").toString()));
            eegService.save(result);

            return ResponseEntity.ok(mlResp);
        } catch(Exception e){
            e.printStackTrace();
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(Map.of("error", e.getMessage()));
        }
    }
}

