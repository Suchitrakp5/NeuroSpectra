package com.neurospectra.repository;

import com.neurospectra.model.VideoAnalysis;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.List;

@Repository
public interface VideoAnalysisRepository extends JpaRepository<VideoAnalysis, Long> {
    List<VideoAnalysis> findByPatientName(String patientName);
    List<VideoAnalysis> findByAnalysisStatus(String status);
    List<VideoAnalysis> findByRiskLevel(String riskLevel);
    
}
