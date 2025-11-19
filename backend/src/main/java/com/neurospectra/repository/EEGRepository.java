package com.neurospectra.repository;

import org.springframework.data.jpa.repository.JpaRepository;

import com.neurospectra.model.EEGResult;

public interface EEGRepository extends JpaRepository<EEGResult, Long> {}