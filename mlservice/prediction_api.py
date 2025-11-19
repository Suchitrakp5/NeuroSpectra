from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import pandas as pd
import joblib
import librosa
import os
from werkzeug.utils import secure_filename
import traceback

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'm4a'}
MODEL_PATH = 'model/audio_autism_model.pkl'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Global model variable
model_data = None


class AudioFeatureExtractor:
    """Extract autism-relevant features from audio files"""
    
    @staticmethod
    def extract_features(audio_path):
        """
        Extract the same 8 features as Phase 1 (React tool)
        
        Returns:
            dict: Feature dictionary with all 8 features
        """
        try:
            # Load audio
            y, sr = librosa.load(audio_path, sr=None)
            duration = len(y) / sr
            
            # 1. RMS Energy
            rms = librosa.feature.rms(y=y)[0]
            rms_energy = np.mean(rms) * 100
            
            # 2. Zero Crossing Rate
            zcr = librosa.feature.zero_crossing_rate(y)[0]
            zcr_mean = np.mean(zcr) * 100
            
            # 3. Estimated Pitch (using ZCR approximation)
            estimated_pitch = zcr_mean * sr / 2
            
            # 4. Energy Variance (Prosody indicator)
            energy_variance = np.std(rms) * 100
            
            # 5. Prosody Score (0-100 based on energy variance)
            prosody_score = min(100, energy_variance * 10)
            
            # 6. Pitch Variability
            pitch_variability = zcr_mean
            
            # 7. Pause Count (silence detection)
            threshold = np.mean(rms) * 0.1
            is_silent = rms < threshold
            pause_count = 0
            in_pause = False
            
            for silent in is_silent:
                if silent and not in_pause:
                    pause_count += 1
                    in_pause = True
                elif not silent:
                    in_pause = False
            
            # 8. Speaking Rate
            speaking_rate = (len(y) / sr) / duration * 60 if duration > 0 else 0
            
            features = {
                'duration': round(duration, 2),
                'sample_rate': sr,
                'rms_energy': round(rms_energy, 2),
                'estimated_pitch': round(estimated_pitch, 2),
                'zero_crossing_rate': round(zcr_mean, 4),
                'prosody_score': round(prosody_score, 1),
                'pitch_variability': round(pitch_variability, 2),
                'pause_count': int(pause_count),
                'energy_variance': round(energy_variance, 2),
                'speaking_rate': round(speaking_rate, 1)
            }
            
            return features
            
        except Exception as e:
            raise Exception(f"Error extracting features: {str(e)}")
    
    @staticmethod
    def features_to_array(features):
        """Convert feature dict to array for ML model (8 features)"""
        return [
            features['rms_energy'],
            features['estimated_pitch'],
            features['zero_crossing_rate'],
            features['prosody_score'],
            features['pitch_variability'],
            features['pause_count'],
            features['energy_variance'],
            features['speaking_rate']
        ]


def load_model():
    """Load the trained autism detection model"""
    global model_data
    try:
        if not os.path.exists(MODEL_PATH):
            print(f"Warning: Model file not found at {MODEL_PATH}")
            print("Please train the model first using train_audio_model.py")
            return False
        
        model_data = joblib.load(MODEL_PATH)
        print("✓ Model loaded successfully!")
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        return False


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model_data is not None,
        'version': '3.0'
    })


@app.route('/api/extract-features', methods=['POST'])
def extract_features_endpoint():
    """
    Extract features from uploaded audio file
    Returns the same features as React tool (Phase 1)
    """
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    file = request.files['audio']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: WAV, MP3, OGG, M4A'}), 400
    
    try:
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract features
        extractor = AudioFeatureExtractor()
        features = extractor.extract_features(filepath)
        
        # Clean up
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'features': features,
            'message': 'Features extracted successfully'
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/predict', methods=['POST'])
def predict_autism():
    """
    Main prediction endpoint - Upload audio and get autism detection result
    
    Returns:
        - prediction: "Autism" or "Typical"
        - confidence: Probability score (0-1)
        - features: All extracted features
        - risk_level: Low/Medium/High
    """
    if model_data is None:
        return jsonify({
            'error': 'Model not loaded. Please train the model first.',
            'help': 'Run train_audio_model.py to train the model'
        }), 503
    
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    file = request.files['audio']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: WAV, MP3, OGG, M4A'}), 400
    
    try:
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract features
        extractor = AudioFeatureExtractor()
        features = extractor.extract_features(filepath)
        feature_array = extractor.features_to_array(features)
        
        # Scale features
        scaler = model_data['scaler']
        features_scaled = scaler.transform([feature_array])
        
        # Make prediction
        model = model_data['model']
        prediction = model.predict(features_scaled)[0]
        
        # Get confidence
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(features_scaled)[0]
            confidence = float(max(proba))
            autism_probability = float(proba[1])  # Probability of autism
        else:
            confidence = None
            autism_probability = None
        
        # Determine risk level
        if autism_probability:
            if autism_probability >= 0.7:
                risk_level = "High"
            elif autism_probability >= 0.4:
                risk_level = "Medium"
            else:
                risk_level = "Low"
        else:
            risk_level = "Unknown"
        
        # Clean up
        os.remove(filepath)
        
        # Prepare response
        result = {
            'success': True,
            'prediction': 'Autism' if prediction == 1 else 'Typical',
            'prediction_code': int(prediction),
            'confidence': round(confidence * 100, 2) if confidence else None,
            'autism_probability': round(autism_probability * 100, 2) if autism_probability else None,
            'risk_level': risk_level,
            'features': features,
            'interpretation': {
                'rms_energy': 'High' if features['rms_energy'] > 5 else 'Normal',
                'prosody_score': 'Low variance' if features['prosody_score'] < 30 else 'Normal variance',
                'pause_count': 'Many pauses' if features['pause_count'] > 50 else 'Normal pauses',
                'pitch_variability': 'Monotone' if features['pitch_variability'] < 5 else 'Variable'
            },
            'recommendation': get_recommendation(prediction, autism_probability)
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/predict-from-features', methods=['POST'])
def predict_from_features():
    """
    Predict from pre-extracted features (from CSV or Phase 1)
    """
    if model_data is None:
        return jsonify({'error': 'Model not loaded. Please train the model first.'}), 503
    
    try:
        data = request.json
        
        # Debug: Print received data
        print("=" * 60)
        print("Received data:", data)
        print("=" * 60)
        
        if not data:
            return jsonify({'error': 'No JSON data received'}), 400
        
        # Extract features with better error handling
        required_fields = [
            'rms_energy', 'estimated_pitch', 'zero_crossing_rate',
            'prosody_score', 'pitch_variability', 'pause_count',
            'energy_variance', 'speaking_rate'
        ]
        
        # Check for missing fields
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}',
                'received_fields': list(data.keys()),
                'required_fields': required_fields
            }), 400
        
        # Extract features from JSON
        feature_array = [
            float(data['rms_energy']),
            float(data['estimated_pitch']),
            float(data['zero_crossing_rate']),
            float(data['prosody_score']),
            float(data['pitch_variability']),
            int(data['pause_count']),
            float(data['energy_variance']),
            float(data['speaking_rate'])
        ]
        
        print("Feature array:", feature_array)
        
        # Scale and predict
        scaler = model_data['scaler']
        features_scaled = scaler.transform([feature_array])
        
        model = model_data['model']
        prediction = model.predict(features_scaled)[0]
        
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(features_scaled)[0]
            confidence = float(max(proba))
            autism_probability = float(proba[1])
        else:
            confidence = None
            autism_probability = None
        
        result = {
            'success': True,
            'prediction': 'Autism' if prediction == 1 else 'Typical',
            'confidence': round(confidence * 100, 2) if confidence else None,
            'autism_probability': round(autism_probability * 100, 2) if autism_probability else None,
            'features_used': {
                'rms_energy': feature_array[0],
                'estimated_pitch': feature_array[1],
                'zero_crossing_rate': feature_array[2],
                'prosody_score': feature_array[3],
                'pitch_variability': feature_array[4],
                'pause_count': feature_array[5],
                'energy_variance': feature_array[6],
                'speaking_rate': feature_array[7]
            }
        }
        
        print("Result:", result)
        print("=" * 60)
        
        return jsonify(result)
        
    except KeyError as e:
        error_msg = f'Missing required field: {str(e)}'
        print(f"KeyError: {error_msg}")
        traceback.print_exc()
        return jsonify({
            'error': error_msg,
            'received_data': data if 'data' in locals() else None
        }), 400
        
    except ValueError as e:
        error_msg = f'Invalid data type: {str(e)}'
        print(f"ValueError: {error_msg}")
        traceback.print_exc()
        return jsonify({'error': error_msg}), 400
        
    except Exception as e:
        error_msg = f'Prediction failed: {str(e)}'
        print(f"Exception: {error_msg}")
        traceback.print_exc()
        return jsonify({
            'error': error_msg,
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/batch-predict', methods=['POST'])
def batch_predict():
    """
    Batch prediction for multiple audio files
    Upload multiple files and get predictions for all
    """
    if model_data is None:
        return jsonify({'error': 'Model not loaded'}), 503
    
    if 'audio_files' not in request.files:
        return jsonify({'error': 'No audio files provided'}), 400
    
    files = request.files.getlist('audio_files')
    
    if not files:
        return jsonify({'error': 'No files selected'}), 400
    
    results = []
    extractor = AudioFeatureExtractor()
    scaler = model_data['scaler']
    model = model_data['model']
    
    for file in files:
        if not allowed_file(file.filename):
            results.append({
                'filename': file.filename,
                'error': 'Invalid file type'
            })
            continue
        
        try:
            # Save and process
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Extract and predict
            features = extractor.extract_features(filepath)
            feature_array = extractor.features_to_array(features)
            features_scaled = scaler.transform([feature_array])
            prediction = model.predict(features_scaled)[0]
            
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(features_scaled)[0]
                confidence = float(max(proba))
            else:
                confidence = None
            
            results.append({
                'filename': file.filename,
                'prediction': 'Autism' if prediction == 1 else 'Typical',
                'confidence': round(confidence * 100, 2) if confidence else None
            })
            
            # Clean up
            os.remove(filepath)
            
        except Exception as e:
            results.append({
                'filename': file.filename,
                'error': str(e)
            })
    
    return jsonify({
        'success': True,
        'total_files': len(files),
        'results': results
    })


def get_recommendation(prediction, probability):
    """Generate recommendation based on prediction"""
    if prediction == 1:  # Autism detected
        if probability and probability >= 0.7:
            return "High probability of autism detected. Recommend professional evaluation by a speech-language pathologist or developmental pediatrician."
        else:
            return "Possible autism indicators detected. Consider consultation with a healthcare professional for comprehensive assessment."
    else:  # Typical
        return "Speech patterns appear typical. Continue monitoring developmental milestones. Consult healthcare provider if concerns arise."


@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get information about the loaded model"""
    if model_data is None:
        return jsonify({'error': 'Model not loaded'}), 503
    
    model = model_data['model']
    model_type = type(model).__name__
    feature_names = model_data.get('feature_names', [])
    
    info = {
        'model_type': model_type,
        'features': feature_names,
        'num_features': len(feature_names),
        'status': 'loaded'
    }
    
    # Add model-specific info
    if hasattr(model, 'n_estimators'):
        info['n_estimators'] = model.n_estimators
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        info['feature_importance'] = {
            feature_names[i]: round(float(importances[i]), 4)
            for i in range(len(feature_names))
        }
    
    return jsonify(info)


if __name__ == '__main__':
    print("=" * 60)
    print("NeuroSpectra - Phase 3: Prediction API Server")
    print("=" * 60)
    print("\nStarting server...")
    
    # Load model
    if load_model():
        print("\n✓ Model loaded successfully")
        print("\nAPI Endpoints:")
        print("  POST /api/extract-features  - Extract features from audio")
        print("  POST /api/predict           - Upload audio for autism detection")
        print("  POST /api/predict-from-features - Predict from feature values")
        print("  POST /api/batch-predict     - Batch prediction for multiple files")
        print("  GET  /api/model-info        - Get model information")
        print("  GET  /health                - Health check")
        print("\nServer running on http://localhost:5000")
        print("=" * 60)
    else:
        print("\n⚠ Warning: Model not loaded")
        print("Train the model first using train_audio_model.py")
        print("Server will start but predictions will fail")
        print("=" * 60)
    
    app.run(debug=True, port=5000)