# app.py - Combined EEG and Audio Analysis Service
import os
import uuid
import joblib
import traceback
import cv2
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from utils.preprocess import load_edf, extract_features_from_raw
from model.audio_analyzer import AudioAnalyzer
from model.video_analyzer import VideoAnalyzer
import numpy as np

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_DIR = "model"
UPLOAD_FOLDER = "uploads"
ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'm4a', 'ogg', 'flac', 'webm'}

# Create uploads folder
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -----------------------------
# Load EEG model function
def load_latest_model():
    files = [f for f in os.listdir(MODEL_DIR) if f.startswith("autism_model") and f.endswith(".pkl")]
    if not files:
        raise FileNotFoundError("No model found. Run train_model.py first.")
    files.sort()
    latest_path = os.path.join(MODEL_DIR, files[-1])
    obj = joblib.load(latest_path)
    model = obj.get("model")
    scaler = obj.get("scaler")
    accuracy = obj.get("accuracy")
    print(f"Loading EEG model from: {latest_path}, accuracy: {accuracy}")
    return model, scaler, files[-1], accuracy

# Load EEG model on startup
model, scaler, model_version, model_accuracy = None, None, None, None
try:
    model, scaler, model_version, model_accuracy = load_latest_model()
    print("✅ Loaded EEG model:", model_version, "Accuracy:", model_accuracy)
except Exception as e:
    print("⚠ EEG Model not loaded:", e)

# Initialize Audio Analyzer
audio_analyzer = AudioAnalyzer()
print("✅ Audio Analyzer initialized")

# Helper function for audio files
def allowed_audio_file(filename: str) -> bool:
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_AUDIO_EXTENSIONS

# -----------------------------
# EEG ANALYSIS ENDPOINT (Existing)
# -----------------------------
@app.post("/predict")
async def predict_eeg(file: UploadFile = File(...)):
    """EEG Analysis - Predict autism from EEG data"""
    try:
        contents = await file.read()
        if not contents:
            return JSONResponse({"error": "Empty file"}, status_code=400)

        os.makedirs("uploads", exist_ok=True)
        tmp_path = os.path.join("uploads", f"{uuid.uuid4().hex}_{file.filename}")
        with open(tmp_path, "wb") as f:
            f.write(contents)

        # Load EEG
        raw = load_edf(tmp_path, resample_sfreq=250)
        feats = extract_features_from_raw(raw)
        if len(feats) == 0:
            return JSONResponse({"error": "Failed to extract features"}, status_code=500)

        X_input = scaler.transform(np.array(feats))  # scale features

        # Predict
        pred = int(model.predict(X_input)[0])
        probs = model.predict_proba(X_input)[0]
        confidence = float(np.max(probs))

        os.remove(tmp_path)

        return {
            "prediction": "Autistic" if pred == 1 else "Control",
            "confidence": confidence,
            "accuracy": model_accuracy,
            "model_version": model_version
        }

    except Exception as ex:
        traceback.print_exc()
        return JSONResponse({"error": str(ex)}, status_code=500)
    
# -----------------------------
# AUDIO ANALYSIS ENDPOINT (New)
# -----------------------------

# -----------------------------
# AUDIO ANALYSIS ENDPOINT (Fixed)
# -----------------------------

@app.post("/api/audio/analyze")
async def analyze_audio(audio: UploadFile = File(...)):
    """Audio Analysis - Analyze speech patterns for autism assessment"""
    try:
        # Check if file is present
        if not audio.filename:
            return JSONResponse({
                "error": "No audio file provided",
                "voiceToneScore": 0.0,
                "speechRhythmScore": 0.0,
                "prosodyScore": 0.0,
                "overallScore": 0.0,
                "summary": "No file uploaded",
                "recommendations": [],
                "analysisData": {},
                "detailedAnalysis": {}
            }, status_code=400)
        
        # Validate file type (WAV only)
        if not audio.filename.lower().endswith('.wav'):
            return JSONResponse({
                "error": "Only WAV files are supported. Please upload a .wav file.",
                "voiceToneScore": 0.0,
                "speechRhythmScore": 0.0,
                "prosodyScore": 0.0,
                "overallScore": 0.0,
                "summary": "Invalid file format. Only WAV files are accepted.",
                "recommendations": ["Convert your audio to WAV format before uploading"],
                "analysisData": {},
                "detailedAnalysis": {}
            }, status_code=400)
        
        # Read file contents
        contents = await audio.read()
        if not contents:
            return JSONResponse({
                "error": "Empty file",
                "voiceToneScore": 0.0,
                "speechRhythmScore": 0.0,
                "prosodyScore": 0.0,
                "overallScore": 0.0,
                "summary": "File is empty",
                "recommendations": [],
                "analysisData": {},
                "detailedAnalysis": {}
            }, status_code=400)
        
        # Save file temporarily
        filename = f"{uuid.uuid4().hex}_{audio.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        with open(filepath, "wb") as f:
            f.write(contents)
        
        try:
            # Analyze audio
            print(f"📊 Analyzing: {filepath}")
            result = audio_analyzer.analyze(filepath)
            
            # Debug output
            print("=" * 50)
            print("🔍 Analysis Result:")
            print(f"Voice Tone Score: {result.get('voiceToneScore')}")
            print(f"Speech Rhythm Score: {result.get('speechRhythmScore')}")
            print(f"Prosody Score: {result.get('prosodyScore')}")
            print(f"Overall Score: {result.get('overallScore')}")
            print(f"Summary: {result.get('summary')}")
            print(f"Recommendations: {len(result.get('recommendations', []))} items")
            print("=" * 50)
            
            # Clean up
            if os.path.exists(filepath):
                os.remove(filepath)
            
            return JSONResponse(result, status_code=200)
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(filepath):
                os.remove(filepath)
            
            print(f"❌ Analysis failed: {str(e)}")
            traceback.print_exc()
            
            return JSONResponse({
                "error": f"Analysis failed: {str(e)}",
                "voiceToneScore": 0.0,
                "speechRhythmScore": 0.0,
                "prosodyScore": 0.0,
                "overallScore": 0.0,
                "summary": f"Analysis failed: {str(e)}",
                "recommendations": ["Please try uploading a different WAV file"],
                "analysisData": {},
                "detailedAnalysis": {}
            }, status_code=500)
            
    except Exception as e:
        print(f"💥 Audio Analysis Error: {str(e)}")
        traceback.print_exc()
        return JSONResponse({
            "error": f"Server error: {str(e)}",
            "voiceToneScore": 0.0,
            "speechRhythmScore": 0.0,
            "prosodyScore": 0.0,
            "overallScore": 0.0,
            "summary": f"Server error: {str(e)}",
            "recommendations": [],
            "analysisData": {},
            "detailedAnalysis": {}
        }, status_code=500)
    
# -----------------------------
# VIDEO ANALYSIS ENDPOINT (New)P

# Initialize video analyzer (add after audio_analyzer)
video_analyzer = VideoAnalyzer()
print("✅ Video Analyzer initialized")

# Add this new endpoint
@app.post("/api/video/analyze")
async def analyze_video_endpoint(video: UploadFile = File(...)):
    """
    Video Analysis - Autism Detection from video
    """
    try:
        # Validate file
        if not video.filename.lower().endswith(('.mp4', '.avi', '.mov', '.webm', '.mkv')):
            return JSONResponse({
                "error": "Only video files are supported (MP4, AVI, MOV, WebM, MKV)"
            }, status_code=400)
        
        # Read and save file
        contents = await video.read()
        if not contents:
            return JSONResponse({"error": "Empty file"}, status_code=400)
        
        filename = f"{uuid.uuid4().hex}_{video.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        with open(filepath, "wb") as f:
            f.write(contents)
        
        try:
            # Check if model exists
            model_path = 'model/autism_video_model.pkl'
            
            if not os.path.exists(model_path):
                os.remove(filepath)
                return JSONResponse({
                    "error": "Video model not trained yet. Please train the model first.",
                    "instructions": "Run: python train_video_model.py"
                }, status_code=503)
            
            print(f"📹 Analyzing video: {filepath}")
            
            # Load model
            model_data = joblib.load(model_path)
            model = model_data['model']
            scaler = model_data['scaler']
            model_accuracy = model_data['accuracy']
            
            # Extract features
            features = video_analyzer.extract_features(filepath)
            
            # Scale and predict
            features_scaled = scaler.transform(features.reshape(1, -1))
            prediction = model.predict(features_scaled)[0]
            probabilities = model.predict_proba(features_scaled)[0]
            
            # Get video metadata
            cap = cv2.VideoCapture(filepath)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0
            cap.release()
            
            # Calculate detailed metrics from features
            result = {
                # Basic info
                'duration': round(duration, 2),
                'fps': round(fps, 2),
                'total_frames': frame_count,
                'analyzed_frames': frame_count // 3,  # sample_rate = 3
                'file_size_mb': round(len(contents) / (1024 * 1024), 2),
                
                # Core metrics from features
                'face_detection_rate': round(float(features[1]), 2),
                'avg_eye_contact_score': round(float(features[2]), 2),
                'eye_contact_stability': round(float(features[3]), 2),
                'avg_gaze_deviation': round(float(features[6]), 2),
                'total_blinks': int(features[8]),
                'blink_rate': round(float(features[9]), 2),
                'head_movement_score': round(float(features[13] + features[14] + features[15]), 2),
                'hand_detection_rate': round(float(features[18]), 2),
                'avg_hands_detected': round(float(features[16]), 2),
                
                # ML PREDICTION (Most Important!)
                'autism_indicators': {
                    'prediction': 'Autism' if prediction == 1 else 'Typical',
                    'autism_probability': round(float(probabilities[1]) * 100, 2),
                    'typical_probability': round(float(probabilities[0]) * 100, 2),
                    'confidence': round(float(max(probabilities)) * 100, 2),
                    'risk_level': 'High' if probabilities[1] > 0.7 else 'Medium' if probabilities[1] > 0.4 else 'Low',
                    'risk_score': round(float(probabilities[1]) * 100, 2),
                    'model_accuracy': round(float(model_accuracy) * 100, 2),
                    
                    # Detailed indicators based on features
                    'indicators': {
                        'poor_eye_contact': float(features[2]) < 40,
                        'limited_social_engagement': float(features[19]) < 35,
                        'reduced_facial_expression': float(features[10]) < 0.02,
                        'abnormal_blink_pattern': float(features[9]) < 10 or float(features[9]) > 35,
                        'repetitive_head_movements': float(features[13]) > 0.15 or float(features[13]) < 0.02,
                        'repetitive_hand_gestures': float(features[18]) > 75,
                        'unstable_gaze_pattern': float(features[4]) > 0.3
                    }
                },
                
                # Full results for detailed analysis
                'fullResults': {
                    'prediction': 'Autism' if prediction == 1 else 'Typical',
                    'confidence': round(float(max(probabilities)) * 100, 2),
                    'model_accuracy': round(float(model_accuracy) * 100, 2),
                    'interpretation': (
                        'Strong indicators of autism detected. Professional evaluation recommended.' 
                        if probabilities[1] > 0.7 else
                        'Some autism indicators present. Further assessment may be helpful.' 
                        if probabilities[1] > 0.4 else
                        'Typical developmental patterns observed.'
                    )
                }
            }
            
            # Clean up
            if os.path.exists(filepath):
                os.remove(filepath)
            
            print(f"✅ Analysis complete: {result['autism_indicators']['prediction']} ({result['autism_indicators']['confidence']}%)")
            
            return JSONResponse(result, status_code=200)
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(filepath):
                os.remove(filepath)
            
            print(f"❌ Analysis failed: {str(e)}")
            import traceback
            traceback.print_exc()
            
            return JSONResponse({
                "error": f"Analysis failed: {str(e)}"
            }, status_code=500)
            
    except Exception as e:
        print(f"💥 Video endpoint error: {str(e)}")
        return JSONResponse({
            "error": f"Server error: {str(e)}"
        }, status_code=500)
# -----------------------------
# HEALTH CHECK ENDPOINTS
# -----------------------------
@app.get("/health")
async def health_check():
    """General health check"""
    return {
        "status": "healthy",
        "services": {
            "eeg_analysis": model is not None,
            "audio_analysis": audio_analyzer is not None
        },
        "eeg_model_version": model_version,
        "eeg_model_accuracy": model_accuracy
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "NeuroSpectra ML Service",
        "version": "1.0.0",
        "endpoints": {
            "eeg_analysis": "/predict",
            "audio_analysis": "/api/audio/analyze",
            "health": "/health"
        }
    }

# -----------------------------
# Run the app
# -----------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000, log_level="info")
