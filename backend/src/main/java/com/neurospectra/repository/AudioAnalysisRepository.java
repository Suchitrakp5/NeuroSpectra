package com.neurospectra.repository;

import com.neurospectra.model.AudioAnalysis;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.List;
import java.util.Optional;

@Repository
public interface AudioAnalysisRepository extends JpaRepository<AudioAnalysis, Long> {
    List<AudioAnalysis> findByChildIdOrderByCreatedAtDesc(Long childId);
    
    Optional<AudioAnalysis> findBySessionId(String sessionId);
    
    List<AudioAnalysis> findTop10ByOrderByCreatedAtDesc();
    
    boolean existsBySessionId(String sessionId);
}
