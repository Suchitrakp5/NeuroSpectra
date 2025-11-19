package com.neurospectra.service;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import com.neurospectra.model.EEGResult;
import com.neurospectra.repository.EEGRepository;

@Service
public class EEGService {
    @Autowired
    private EEGRepository repository;

    public EEGResult save(EEGResult result) {
        return repository.save(result);
    }
}
