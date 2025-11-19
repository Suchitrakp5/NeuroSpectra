import React, { useState, useRef, useEffect } from 'react';
import { Upload, Play, Pause, Download, BarChart3, Activity, Brain } from 'lucide-react';

const NeuroSpectra = () => {
  const [audioFile, setAudioFile] = useState(null);
  const [audioUrl, setAudioUrl] = useState(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [features, setFeatures] = useState(null);
  const [waveformData, setWaveformData] = useState([]);
  const [prediction, setPrediction] = useState(null);
  const audioRef = useRef(null);
  const canvasRef = useRef(null);
  const fileInputRef = useRef(null);
  const API_URL = 'http://localhost:5000';

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (file && file.type.startsWith('audio/')) {
      setAudioFile(file);
      const url = URL.createObjectURL(file);
      setAudioUrl(url);
      setFeatures(null);
      await processAudio(file);
    } else {
      alert('Please upload a valid audio file (WAV, MP3, etc.)');
    }
  };

  const processAudio = async (file) => {
    setAnalyzing(true);
    try {
      const arrayBuffer = await file.arrayBuffer();
      const audioContext = new (window.AudioContext || window.webkitAudioContext)();
      const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);      
      const channelData = audioBuffer.getChannelData(0);
      const sampleRate = audioBuffer.sampleRate;
      const duration = audioBuffer.duration;
      
      // Generate waveform data
      const step = Math.floor(channelData.length / 200);
      const waveform = [];
      for (let i = 0; i < channelData.length; i += step) {
        waveform.push(channelData[i]);
      }
      setWaveformData(waveform);
      
      // Extract features
      const extractedFeatures = extractFeatures(channelData, sampleRate, duration);
      setFeatures(extractedFeatures);
      await getPredictionFromAPI(extractedFeatures); // Add this line
    } catch (error) {
      console.error('Error processing audio:', error);
      alert('Error processing audio file');
    }
    setAnalyzing(false);
  };


  const extractFeatures = (audioData, sampleRate, duration) => {
    // Calculate RMS Energy
    let sumSquares = 0;
    for (let i = 0; i < audioData.length; i++) {
      sumSquares += audioData[i] * audioData[i];
    }
    const rmsEnergy = Math.sqrt(sumSquares / audioData.length);
    
    // Calculate Zero Crossing Rate (proxy for pitch/frequency content)
    let zeroCrossings = 0;
    for (let i = 1; i < audioData.length; i++) {
      if ((audioData[i] >= 0 && audioData[i-1] < 0) || (audioData[i] < 0 && audioData[i-1] >= 0)) {
        zeroCrossings++;
      }
    }
    const zcr = zeroCrossings / audioData.length;
    
    // Estimate pitch (simplified)
    const estimatedPitch = (zcr * sampleRate / 2).toFixed(2);
    
    // Calculate energy variance (prosody indicator)
    const windowSize = Math.floor(sampleRate * 0.1);
    const energies = [];
    for (let i = 0; i < audioData.length - windowSize; i += windowSize) {
      let windowEnergy = 0;
      for (let j = 0; j < windowSize; j++) {
        windowEnergy += audioData[i + j] * audioData[i + j];
      }
      energies.push(Math.sqrt(windowEnergy / windowSize));
    }
    const meanEnergy = energies.reduce((a, b) => a + b, 0) / energies.length;
    const variance = energies.reduce((sum, e) => sum + Math.pow(e - meanEnergy, 2), 0) / energies.length;
    const energyVariance = Math.sqrt(variance);
    
    // Detect pauses (silence detection)
    const threshold = rmsEnergy * 0.1;
    let pauseCount = 0;
    let inPause = false;
    for (let i = 0; i < audioData.length; i += Math.floor(sampleRate * 0.01)) {
      const sample = Math.abs(audioData[i]);
      if (sample < threshold && !inPause) {
        pauseCount++;
        inPause = true;
      } else if (sample >= threshold) {
        inPause = false;
      }
    }
    
    // Calculate speaking rate
    const speakingRate = ((audioData.length / sampleRate) / duration * 60).toFixed(1);
    
    // Prosody score (0-100, based on energy variance)
    const prosodyScore = Math.min(100, energyVariance * 1000).toFixed(1);
    
    // Pitch variability
    const pitchVariability = (zcr * 100).toFixed(2);
    
    return {
      duration: duration.toFixed(2),
      sampleRate,
      rmsEnergy: (rmsEnergy * 100).toFixed(2),
      estimatedPitch,
      zeroCrossingRate: (zcr * 100).toFixed(4),
      prosodyScore,
      pitchVariability,
      pauseCount,
      energyVariance: (energyVariance * 100).toFixed(2),
      speakingRate
    };
  };


  const getPredictionFromAPI = async (featureData) => {
  try {
    const response = await fetch(`${API_URL}/api/predict-from-features`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        rms_energy: parseFloat(featureData.rmsEnergy),
        estimated_pitch: parseFloat(featureData.estimatedPitch),
        zero_crossing_rate: parseFloat(featureData.zeroCrossingRate),
        prosody_score: parseFloat(featureData.prosodyScore),
        pitch_variability: parseFloat(featureData.pitchVariability),
        pause_count: parseInt(featureData.pauseCount),
        energy_variance: parseFloat(featureData.energyVariance),
        speaking_rate: parseFloat(featureData.speakingRate)
      })
    });

    if (response.ok) {
      const result = await response.json();
      setPrediction(result);
    }
  } catch (error) {
    console.error('API error:', error);
  }
};

  const togglePlayPause = () => {
    if (audioRef.current) {
      if (isPlaying) {
        audioRef.current.pause();
      } else {
        audioRef.current.play();
      }
      setIsPlaying(!isPlaying);
    }
  };

  const exportFeatures = () => {
    if (!features) return;
    
    const csvContent = [
      'Feature,Value',
      `Duration (seconds),${features.duration}`,
      `Sample Rate,${features.sampleRate}`,
      `RMS Energy,${features.rmsEnergy}`,
      `Estimated Pitch (Hz),${features.estimatedPitch}`,
      `Zero Crossing Rate,${features.zeroCrossingRate}`,
      `Prosody Score,${features.prosodyScore}`,
      `Pitch Variability,${features.pitchVariability}`,
      `Pause Count,${features.pauseCount}`,
      `Energy Variance,${features.energyVariance}`,
      `Speaking Rate,${features.speakingRate}`
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `neurospectra_features_${audioFile?.name || 'audio'}.csv`;
    a.click();
  };

  useEffect(() => {
    if (waveformData.length > 0 && canvasRef.current) {
      const canvas = canvasRef.current;
      const ctx = canvas.getContext('2d');
      const width = canvas.width;
      const height = canvas.height;
      
      ctx.clearRect(0, 0, width, height);
      
      // Draw waveform
      ctx.strokeStyle = '#8b5cf6';
      ctx.lineWidth = 2;
      ctx.beginPath();
      
      const step = width / waveformData.length;
      for (let i = 0; i < waveformData.length; i++) {
        const x = i * step;
        const y = (waveformData[i] + 1) * height / 2;
        if (i === 0) {
          ctx.moveTo(x, y);
        } else {
          ctx.lineTo(x, y);
        }
      }
      ctx.stroke();
      
      // Draw center line
      ctx.strokeStyle = '#4b5563';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, height / 2);
      ctx.lineTo(width, height / 2);
      ctx.stroke();
    }
  }, [waveformData]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-800 p-6">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-6 border border-white/20">
          <div className="flex items-center gap-4 mb-2">
            <div className="bg-gradient-to-r from-pink-500 to-purple-600 p-3 rounded-xl">
              <Brain className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-white">NeuroSpectra</h1>
              <p className="text-purple-200">Autism Detection Audio Analysis System</p>
            </div>
          </div>
          
          <div className="bg-blue-500/20 border border-blue-400/30 rounded-lg p-4 mt-4">
            <p className="text-sm text-blue-100">
              <strong>How to use:</strong> Upload a WAV audio file (3-15 seconds recommended). The system will analyze speech patterns including pitch, prosody, energy, and rhythm - key indicators for autism detection research.
            </p>
          </div>
        </div>

        {/* Upload Section */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 mb-6 border border-white/20">
          <div className="flex items-center gap-2 mb-4">
            <Upload className="w-5 h-5 text-purple-300" />
            <h2 className="text-xl font-semibold text-white">Upload Audio File</h2>
          </div>
          
          <input
            ref={fileInputRef}
            type="file"
            accept="audio/*"
            onChange={handleFileUpload}
            className="hidden"
          />
          
          <button
            onClick={() => fileInputRef.current?.click()}
            className="w-full border-2 border-dashed border-purple-400/50 rounded-xl p-12 hover:border-purple-400 hover:bg-white/5 transition-all cursor-pointer group"
          >
            <div className="flex flex-col items-center gap-3">
              <Upload className="w-12 h-12 text-purple-300 group-hover:text-purple-200 transition-colors" />
              <p className="text-lg text-white font-medium">Choose WAV Audio File</p>
              <p className="text-sm text-purple-200">Click to browse or drag & drop</p>
              <p className="text-xs text-purple-300">Maximum file size: 10MB</p>
            </div>
          </button>

          {audioFile && (
            <div className="mt-4 bg-purple-500/20 border border-purple-400/30 rounded-lg p-4">
              <p className="text-white font-medium">Selected: {audioFile.name}</p>
              <p className="text-purple-200 text-sm">Size: {(audioFile.size / 1024 / 1024).toFixed(2)} MB</p>
            </div>
          )}
        </div>

        {/* Audio Player & Waveform */}
        {audioUrl && (
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-6 border border-white/20">
            <div className="flex items-center gap-2 mb-4">
              <Activity className="w-5 h-5 text-purple-300" />
              <h2 className="text-xl font-semibold text-white">Audio Visualization</h2>
            </div>
            
            <audio ref={audioRef} src={audioUrl} onEnded={() => setIsPlaying(false)} className="hidden" />
            
            <div className="bg-gray-900/50 rounded-lg p-4 mb-4">
              <canvas ref={canvasRef} width={800} height={150} className="w-full h-32 rounded" />
            </div>
            
            <div className="flex justify-center">
              <button
                onClick={togglePlayPause}
                className="bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white px-8 py-3 rounded-lg flex items-center gap-2 font-medium transition-all shadow-lg hover:shadow-xl"
              >
                {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
                {isPlaying ? 'Pause' : 'Play Audio'}
              </button>
            </div>
          </div>
        )}

        {/* Analysis Status */}
        {analyzing && (
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 mb-6 border border-white/20">
            <div className="flex flex-col items-center gap-4">
              <Activity className="w-12 h-12 text-purple-300 animate-pulse" />
              <p className="text-white text-lg font-medium">Analyzing audio patterns...</p>
            </div>
          </div>
        )}

        {prediction && !prediction.error && (
  <div className={`bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-6 border-2 ${
    prediction.prediction === 'Autism' ? 'border-red-400/50' : 'border-green-400/50'
  }`}>
    <h2 className="text-2xl font-bold text-white mb-4">AI Prediction Result</h2>
    
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div className={`p-4 rounded-lg ${
        prediction.prediction === 'Autism' ? 'bg-red-500/20' : 'bg-green-500/20'
      }`}>
        <p className="text-sm text-purple-200 mb-1">Prediction</p>
        <p className="text-3xl font-bold text-white">{prediction.prediction}</p>
      </div>
      
      <div className="bg-blue-500/20 p-4 rounded-lg">
        <p className="text-sm text-purple-200 mb-1">Confidence</p>
        <p className="text-3xl font-bold text-white">{prediction.confidence}%</p>
      </div>
      
      {prediction.autism_probability !== null && (
        <div className="bg-purple-500/20 p-4 rounded-lg">
          <p className="text-sm text-purple-200 mb-1">Autism Probability</p>
          <p className="text-3xl font-bold text-white">{prediction.autism_probability}%</p>
        </div>
      )}
    </div>
  </div>
)}

        {/* Features Display */}
        {features && (
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-2">
                <BarChart3 className="w-5 h-5 text-purple-300" />
                <h2 className="text-xl font-semibold text-white">Extracted Features</h2>
              </div>
              <button
                onClick={exportFeatures}
                className="bg-green-500 hover:bg-green-600 text-white px-4 py-2 rounded-lg flex items-center gap-2 font-medium transition-all"
              >
                <Download className="w-4 h-4" />
                Export CSV
              </button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <FeatureCard
                title="Duration"
                value={`${features.duration}s`}
                description="Total audio length"
                color="blue"
              />
              <FeatureCard
                title="RMS Energy"
                value={features.rmsEnergy}
                description="Average voice intensity"
                color="purple"
              />
              <FeatureCard
                title="Estimated Pitch"
                value={`${features.estimatedPitch} Hz`}
                description="Fundamental frequency"
                color="pink"
              />
              <FeatureCard
                title="Prosody Score"
                value={features.prosodyScore}
                description="Speech rhythm variation (0-100)"
                color="indigo"
              />
              <FeatureCard
                title="Pitch Variability"
                value={features.pitchVariability}
                description="Voice modulation pattern"
                color="violet"
              />
              <FeatureCard
                title="Pause Count"
                value={features.pauseCount}
                description="Number of speech pauses"
                color="fuchsia"
              />
              <FeatureCard
                title="Energy Variance"
                value={features.energyVariance}
                description="Volume variation pattern"
                color="rose"
              />
              <FeatureCard
                title="Speaking Rate"
                value={features.speakingRate}
                description="Speech tempo indicator"
                color="cyan"
              />
              <FeatureCard
                title="Zero Crossing Rate"
                value={features.zeroCrossingRate}
                description="Frequency content measure"
                color="teal"
              />
            </div>

            <div className="mt-6 bg-yellow-500/20 border border-yellow-400/30 rounded-lg p-4">
              <p className="text-yellow-100 text-sm">
                <strong>Next Steps:</strong> Export these features as CSV and use them to train your machine learning model (SVM, Random Forest, or Neural Network) with labeled data (autism vs. typical speech).
              </p>
            </div>
          </div>
        )}

        {/* Instructions */}
        {!audioFile && (
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
            <h3 className="text-lg font-semibold text-white mb-4">Key Features Analyzed</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-purple-100">
              <div className="flex items-start gap-2">
                <div className="w-2 h-2 bg-purple-400 rounded-full mt-2"></div>
                <div>
                  <strong>Pitch Analysis:</strong> Detects monotone speech patterns common in autism
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-2 h-2 bg-pink-400 rounded-full mt-2"></div>
                <div>
                  <strong>Prosody Score:</strong> Measures speech rhythm and intonation variations
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-2 h-2 bg-indigo-400 rounded-full mt-2"></div>
                <div>
                  <strong>Energy Patterns:</strong> Analyzes volume variations and emphasis
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-2 h-2 bg-violet-400 rounded-full mt-2"></div>
                <div>
                  <strong>Pause Detection:</strong> Identifies unusual pausing patterns
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

const FeatureCard = ({ title, value, description, color }) => {
  const colorClasses = {
    blue: 'from-blue-500/20 to-blue-600/20 border-blue-400/30',
    purple: 'from-purple-500/20 to-purple-600/20 border-purple-400/30',
    pink: 'from-pink-500/20 to-pink-600/20 border-pink-400/30',
    indigo: 'from-indigo-500/20 to-indigo-600/20 border-indigo-400/30',
    violet: 'from-violet-500/20 to-violet-600/20 border-violet-400/30',
    fuchsia: 'from-fuchsia-500/20 to-fuchsia-600/20 border-fuchsia-400/30',
    rose: 'from-rose-500/20 to-rose-600/20 border-rose-400/30',
    cyan: 'from-cyan-500/20 to-cyan-600/20 border-cyan-400/30',
    teal: 'from-teal-500/20 to-teal-600/20 border-teal-400/30'
  };

  return (
    <div className={`bg-gradient-to-br ${colorClasses[color]} border rounded-lg p-4`}>
      <p className="text-purple-200 text-sm mb-1">{title}</p>
      <p className="text-white text-2xl font-bold mb-1">{value}</p>
      <p className="text-purple-300 text-xs">{description}</p>
    </div>
  );
};

export default NeuroSpectra;