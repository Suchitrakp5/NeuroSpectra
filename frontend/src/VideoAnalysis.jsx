import React, { useState, useRef } from 'react';
import { Upload, Video, Eye, Hand, Activity, Brain, AlertCircle, CheckCircle } from 'lucide-react';

const VideoAnalysis = () => {
  const [videoFile, setVideoFile] = useState(null);
  const [videoUrl, setVideoUrl] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [results, setResults] = useState(null);
  const [statusMessage, setStatusMessage] = useState('');
  const [patientName, setPatientName] = useState('');
  const fileInputRef = useRef(null);
  
  // FIXED: Changed from 8080 to 5000 (FastAPI default port)
  const API_URL = 'http://localhost:5000';

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    const validTypes = ['video/mp4', 'video/avi', 'video/mov', 'video/webm', 'video/mkv'];
    if (!validTypes.includes(file.type) && !file.name.match(/\.(mp4|avi|mov|webm|mkv)$/i)) {
      alert('Please upload a valid video file (MP4, AVI, MOV, WebM, MKV)');
      return;
    }
    
    if (file.size > 100 * 1024 * 1024) {
      alert('File too large! Maximum size is 100MB');
      return;
    }
    
    setVideoFile(file);
    const url = URL.createObjectURL(file);
    setVideoUrl(url);
    setResults(null);
    setStatusMessage('');
  };

  const analyzeVideo = async () => {
    if (!videoFile) {
      alert('Please select a video file first');
      return;
    }
    
    if (!patientName.trim()) {
      alert('Please enter patient name');
      return;
    }
    
    setAnalyzing(true);
    setStatusMessage('Uploading and analyzing video...');
    
    const formData = new FormData();
    formData.append('video', videoFile);
    
    try {
      // FIXED: Changed endpoint from /api/video/upload to /api/video/analyze
      const response = await fetch(`${API_URL}/api/video/analyze`, {
        method: 'POST',
        body: formData
      });
      
      if (response.ok) {
        const data = await response.json();
        setResults(data);
        setStatusMessage('Analysis completed successfully!');
        setAnalyzing(false);
      } else {
        const error = await response.json();
        setAnalyzing(false);
        setStatusMessage(`Analysis failed: ${error.error || 'Unknown error'}`);
        alert(`Analysis failed: ${error.error || 'Unknown error'}`);
      }
    } catch (error) {
      console.error('Error:', error);
      setAnalyzing(false);
      setStatusMessage(`Network error: ${error.message}`);
      alert(`Network error: ${error.message}. Make sure FastAPI is running on port 5000.`);
    }
  };

  const getRiskColor = (level) => {
    switch(level?.toLowerCase()) {
      case 'high': return 'red';
      case 'medium': return 'yellow';
      case 'low': return 'green';
      default: return 'gray';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900 p-6">
      <div className="max-w-6xl mx-auto">
        
        {/* Header */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-6 border border-white/20">
          <div className="flex items-center gap-4 mb-2">
            <div className="bg-gradient-to-r from-blue-500 to-purple-600 p-3 rounded-xl">
              <Video className="w-8 h-8 text-white" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-white">Video Analysis</h1>
              <p className="text-purple-200">Autism Detection through Facial & Behavioral Analysis</p>
            </div>
          </div>
          
          <div className="bg-blue-500/20 border border-blue-400/30 rounded-lg p-4 mt-4">
            <p className="text-sm text-blue-100">
              <strong>How to use:</strong> Upload a video (MP4, AVI, MOV). The system analyzes eye contact patterns, facial expressions, head movements, and hand gestures - key behavioral indicators for autism assessment.
            </p>
          </div>
        </div>

        {/* Upload Section */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 mb-6 border border-white/20">
          <div className="flex items-center gap-2 mb-4">
            <Upload className="w-5 h-5 text-purple-300" />
            <h2 className="text-xl font-semibold text-white">Upload Video File</h2>
          </div>
          
          <div className="mb-4">
            <label className="block text-white font-medium mb-2">Patient Name</label>
            <input
              type="text"
              value={patientName}
              onChange={(e) => setPatientName(e.target.value)}
              placeholder="Enter patient name"
              disabled={analyzing}
              className="w-full px-4 py-3 bg-white/10 border border-purple-400/30 rounded-lg text-white placeholder-purple-300/50 focus:outline-none focus:border-purple-400 disabled:opacity-50"
            />
          </div>
          
          <input
            ref={fileInputRef}
            type="file"
            accept="video/*"
            onChange={handleFileUpload}
            className="hidden"
            disabled={analyzing}
          />
          
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={analyzing}
            className="w-full border-2 border-dashed border-purple-400/50 rounded-xl p-12 hover:border-purple-400 hover:bg-white/5 transition-all cursor-pointer group disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <div className="flex flex-col items-center gap-3">
              <Video className="w-12 h-12 text-purple-300 group-hover:text-purple-200 transition-colors" />
              <p className="text-lg text-white font-medium">Choose Video File</p>
              <p className="text-sm text-purple-200">Click to browse or drag & drop</p>
              <p className="text-xs text-purple-300">Supported: MP4, AVI, MOV, WebM (Max: 100MB)</p>
            </div>
          </button>

          {videoFile && (
            <div className="mt-4 bg-purple-500/20 border border-purple-400/30 rounded-lg p-4">
              <p className="text-white font-medium">Selected: {videoFile.name}</p>
              <p className="text-purple-200 text-sm">Size: {(videoFile.size / 1024 / 1024).toFixed(2)} MB</p>
              
              <button
                onClick={analyzeVideo}
                disabled={analyzing || !patientName.trim()}
                className="mt-4 w-full bg-gradient-to-r from-purple-500 to-pink-500 text-white font-semibold py-3 px-6 rounded-lg hover:from-purple-600 hover:to-pink-600 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {analyzing ? (
                  <>
                    <Activity className="w-5 h-5 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <CheckCircle className="w-5 h-5" />
                    Start Analysis
                  </>
                )}
              </button>
            </div>
          )}
        </div>

        {/* Video Player */}
        {videoUrl && !results && (
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-6 border border-white/20">
            <h2 className="text-xl font-semibold text-white mb-4">Video Preview</h2>
            <video
              src={videoUrl}
              controls
              className="w-full rounded-lg"
              style={{ maxHeight: '400px' }}
            />
          </div>
        )}

        {/* Analysis Progress */}
        {analyzing && (
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 mb-6 border border-white/20">
            <div className="flex flex-col items-center gap-4">
              <Activity className="w-12 h-12 text-purple-300 animate-pulse" />
              <p className="text-white text-lg font-medium">{statusMessage}</p>
              <div className="w-full bg-gray-700 rounded-full h-4">
                <div
                  className="bg-gradient-to-r from-purple-500 to-pink-500 h-4 rounded-full transition-all duration-500 animate-pulse"
                  style={{ width: '60%' }}
                />
              </div>
            </div>
          </div>
        )}

        {/* Results */}
        {results && !analyzing && (
          <>
            {/* Risk Assessment */}
            <div className={`bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-6 border-2 border-${getRiskColor(results.autism_indicators?.risk_level)}-400/50`}>
              <div className="flex items-center gap-3 mb-4">
                <Brain className="w-6 h-6 text-white" />
                <h2 className="text-2xl font-bold text-white">Autism Risk Assessment</h2>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                <div className={`bg-${getRiskColor(results.autism_indicators?.risk_level)}-500/20 p-4 rounded-lg border border-${getRiskColor(results.autism_indicators?.risk_level)}-400/30`}>
                  <p className="text-sm text-purple-200 mb-1">Prediction</p>
                  <p className="text-3xl font-bold text-white">{results.autism_indicators?.prediction}</p>
                </div>
                
                <div className="bg-purple-500/20 p-4 rounded-lg border border-purple-400/30">
                  <p className="text-sm text-purple-200 mb-1">Confidence</p>
                  <p className="text-3xl font-bold text-white">{results.autism_indicators?.confidence}%</p>
                </div>
                
                <div className="bg-blue-500/20 p-4 rounded-lg border border-blue-400/30">
                  <p className="text-sm text-purple-200 mb-1">Model Accuracy</p>
                  <p className="text-3xl font-bold text-white">{results.autism_indicators?.model_accuracy}%</p>
                </div>
              </div>

              {/* Interpretation */}
              <div className="bg-white/5 rounded-lg p-4 mb-4">
                <h3 className="text-white font-semibold mb-2">Clinical Interpretation:</h3>
                <p className="text-purple-100">{results.fullResults?.interpretation}</p>
              </div>

              {/* Indicators */}
              <div className="bg-white/5 rounded-lg p-4">
                <h3 className="text-white font-semibold mb-3">Detected Indicators:</h3>
                <div className="grid grid-cols-2 gap-3">
                  {results.autism_indicators?.indicators && Object.entries(results.autism_indicators.indicators).map(([key, value]) => (
                    <div key={key} className="flex items-center gap-2">
                      {value ? (
                        <AlertCircle className="w-5 h-5 text-red-400" />
                      ) : (
                        <CheckCircle className="w-5 h-5 text-green-400" />
                      )}
                      <span className={`text-sm ${value ? 'text-red-200' : 'text-green-200'}`}>
                        {key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Detailed Metrics */}
            <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 mb-6 border border-white/20">
              <h2 className="text-xl font-semibold text-white mb-6">Detailed Analysis</h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                <MetricCard
                  icon={<Eye className="w-6 h-6" />}
                  title="Eye Contact Score"
                  value={results.avg_eye_contact_score}
                  unit="/100"
                  description="Average eye contact quality"
                  color="blue"
                />
                
                <MetricCard
                  icon={<Eye className="w-6 h-6" />}
                  title="Gaze Stability"
                  value={results.eye_contact_stability}
                  description="Eye movement consistency"
                  color="cyan"
                />
                
                <MetricCard
                  icon={<Eye className="w-6 h-6" />}
                  title="Gaze Deviation"
                  value={results.avg_gaze_deviation}
                  description="Average gaze direction offset"
                  color="indigo"
                />
                
                <MetricCard
                  icon={<Activity className="w-6 h-6" />}
                  title="Blink Rate"
                  value={results.blink_rate}
                  unit="/min"
                  description="Blinks per minute"
                  color="purple"
                />
                
                <MetricCard
                  icon={<Activity className="w-6 h-6" />}
                  title="Total Blinks"
                  value={results.total_blinks}
                  description="Total blinks detected"
                  color="violet"
                />
                
                <MetricCard
                  icon={<Activity className="w-6 h-6" />}
                  title="Head Movement"
                  value={results.head_movement_score}
                  description="Head pose variability"
                  color="fuchsia"
                />
                
                <MetricCard
                  icon={<Hand className="w-6 h-6" />}
                  title="Hand Detection Rate"
                  value={results.hand_detection_rate}
                  unit="%"
                  description="Frames with hands visible"
                  color="pink"
                />
                
                <MetricCard
                  icon={<Hand className="w-6 h-6" />}
                  title="Avg Hands Detected"
                  value={results.avg_hands_detected}
                  description="Average hands per frame"
                  color="rose"
                />
                
                <MetricCard
                  icon={<Brain className="w-6 h-6" />}
                  title="Face Detection Rate"
                  value={results.face_detection_rate}
                  unit="%"
                  description="Frames with face detected"
                  color="teal"
                />
              </div>
            </div>

            {/* Technical Details */}
            <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
              <h2 className="text-xl font-semibold text-white mb-4">Technical Details</h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                <div>
                  <p className="text-purple-300">Duration</p>
                  <p className="text-white font-semibold">{results.duration}s</p>
                </div>
                <div>
                  <p className="text-purple-300">FPS</p>
                  <p className="text-white font-semibold">{results.fps}</p>
                </div>
                <div>
                  <p className="text-purple-300">Total Frames</p>
                  <p className="text-white font-semibold">{results.total_frames}</p>
                </div>
                <div>
                  <p className="text-purple-300">Analyzed Frames</p>
                  <p className="text-white font-semibold">{results.analyzed_frames}</p>
                </div>
              </div>
            </div>
          </>
        )}

        {/* Instructions */}
        {!videoFile && !analyzing && (
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
            <h3 className="text-lg font-semibold text-white mb-4">What We Analyze</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-purple-100">
              <div className="flex items-start gap-2">
                <div className="w-2 h-2 bg-blue-400 rounded-full mt-2"></div>
                <div>
                  <strong>Eye Contact:</strong> Measures gaze direction, eye contact duration, and visual engagement patterns
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-2 h-2 bg-purple-400 rounded-full mt-2"></div>
                <div>
                  <strong>Facial Expressions:</strong> Analyzes emotional responsiveness and facial movement patterns
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-2 h-2 bg-pink-400 rounded-full mt-2"></div>
                <div>
                  <strong>Head Movement:</strong> Tracks head pose, nodding, and movement stability
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-2 h-2 bg-indigo-400 rounded-full mt-2"></div>
                <div>
                  <strong>Hand Gestures:</strong> Detects repetitive movements and hand activity patterns
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

// Metric Card Component
const MetricCard = ({ icon, title, value, unit = '', description, color }) => {
  const colorClasses = {
    blue: 'from-blue-500/20 to-blue-600/20 border-blue-400/30',
    cyan: 'from-cyan-500/20 to-cyan-600/20 border-cyan-400/30',
    indigo: 'from-indigo-500/20 to-indigo-600/20 border-indigo-400/30',
    purple: 'from-purple-500/20 to-purple-600/20 border-purple-400/30',
    violet: 'from-violet-500/20 to-violet-600/20 border-violet-400/30',
    fuchsia: 'from-fuchsia-500/20 to-fuchsia-600/20 border-fuchsia-400/30',
    pink: 'from-pink-500/20 to-pink-600/20 border-pink-400/30',
    rose: 'from-rose-500/20 to-rose-600/20 border-rose-400/30',
    teal: 'from-teal-500/20 to-teal-600/20 border-teal-400/30'
  };

  return (
    <div className={`bg-gradient-to-br ${colorClasses[color]} border rounded-lg p-4`}>
      <div className="flex items-center gap-2 mb-2 text-purple-200">
        {icon}
        <p className="text-sm font-medium">{title}</p>
      </div>
      <p className="text-white text-2xl font-bold mb-1">
        {typeof value === 'number' ? value.toFixed(2) : value}
        <span className="text-lg text-purple-300">{unit}</span>
      </p>
      <p className="text-purple-300 text-xs">{description}</p>
    </div>
  );
};

export default VideoAnalysis;