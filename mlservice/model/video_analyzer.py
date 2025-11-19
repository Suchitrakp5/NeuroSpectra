import cv2
import mediapipe as mp
import numpy as np
from datetime import datetime
import os

class VideoAnalyzer:
    """
    Enhanced Video Analyzer for Autism Detection
    Extracts behavioral features from children's videos
    """
    
    def __init__(self):
        print("🔧 Initializing Video Analyzer...")
        
        # MediaPipe Face Mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Face detection
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        print("✅ Video Analyzer initialized")
    
    def extract_features(self, video_path, sample_rate=3):
        """
        Extract numerical features for ML training
        Returns: Feature vector (numpy array)
        """
        print(f"📹 Extracting features from: {os.path.basename(video_path)}")
        
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        # Video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        # Feature storage
        eye_contact_scores = []
        gaze_deviations = []
        blink_events = []
        facial_movements = []
        head_poses = []
        hand_gestures = []
        social_engagement = []
        
        # Tracking
        prev_landmarks = None
        prev_ear = 0.3
        frame_idx = 0
        analyzed = 0
        face_frames = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_idx % sample_rate != 0:
                frame_idx += 1
                continue
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Face detection
            faces = self.face_cascade.detectMultiScale(gray_frame, 1.1, 5, minSize=(50, 50))
            if len(faces) > 0:
                face_frames += 1
            
            # Facial analysis
            face_results = self.face_mesh.process(rgb_frame)
            
            if face_results.multi_face_landmarks:
                landmarks = face_results.multi_face_landmarks[0].landmark
                
                # Eye contact
                eye_data = self._analyze_eye_contact(landmarks)
                eye_contact_scores.append(eye_data['score'])
                gaze_deviations.append(eye_data['deviation'])
                
                # Blink detection
                current_ear = self._get_eye_aspect_ratio(landmarks)
                if current_ear < 0.2 and prev_ear >= 0.2:
                    blink_events.append(1)
                prev_ear = current_ear
                
                # Facial movement
                if prev_landmarks is not None:
                    movement = self._measure_facial_change(landmarks, prev_landmarks)
                    facial_movements.append(movement)
                
                # Head pose
                head_pose = self._analyze_head_pose(landmarks)
                head_poses.append([head_pose['pitch'], head_pose['yaw'], head_pose['roll']])
                
                # Social engagement
                engagement = eye_data['score'] * (1 - abs(head_pose['yaw']))
                social_engagement.append(engagement)
                
                prev_landmarks = landmarks
            
            # Hand detection
            hand_results = self.hands.process(rgb_frame)
            if hand_results.multi_hand_landmarks:
                hand_gestures.append(len(hand_results.multi_hand_landmarks))
            else:
                hand_gestures.append(0)
            
            analyzed += 1
            frame_idx += 1
        
        cap.release()
        
        # Calculate feature vector
        features = self._calculate_feature_vector(
            duration=duration,
            analyzed_frames=analyzed,
            face_frames=face_frames,
            eye_contact_scores=eye_contact_scores,
            gaze_deviations=gaze_deviations,
            blink_events=blink_events,
            facial_movements=facial_movements,
            head_poses=head_poses,
            hand_gestures=hand_gestures,
            social_engagement=social_engagement
        )
        
        print(f"✅ Extracted {len(features)} features")
        return features
    
    def _analyze_eye_contact(self, landmarks):
        """Analyze eye gaze"""
        left_iris = landmarks[468]
        right_iris = landmarks[473]
        
        gaze_x = (left_iris.x + right_iris.x) / 2 - 0.5
        gaze_y = (left_iris.y + right_iris.y) / 2 - 0.5
        
        deviation = np.sqrt(gaze_x**2 + gaze_y**2)
        score = max(0, 100 - (deviation * 300))
        
        return {'score': score, 'deviation': deviation}
    
    def _get_eye_aspect_ratio(self, landmarks):
        """Calculate EAR for blink detection"""
        left_eye = [33, 160, 158, 133, 153, 144]
        
        A = np.linalg.norm(
            np.array([landmarks[left_eye[1]].x, landmarks[left_eye[1]].y]) - 
            np.array([landmarks[left_eye[5]].x, landmarks[left_eye[5]].y])
        )
        B = np.linalg.norm(
            np.array([landmarks[left_eye[2]].x, landmarks[left_eye[2]].y]) - 
            np.array([landmarks[left_eye[4]].x, landmarks[left_eye[4]].y])
        )
        C = np.linalg.norm(
            np.array([landmarks[left_eye[0]].x, landmarks[left_eye[0]].y]) - 
            np.array([landmarks[left_eye[3]].x, landmarks[left_eye[3]].y])
        )
        
        return (A + B) / (2.0 * C) if C > 0 else 0.3
    
    def _measure_facial_change(self, current, prev):
        """Measure facial expression changes"""
        mouth_indices = [61, 291, 0, 17]
        
        changes = []
        for idx in mouth_indices:
            curr = np.array([current[idx].x, current[idx].y])
            prev_pt = np.array([prev[idx].x, prev[idx].y])
            changes.append(np.linalg.norm(curr - prev_pt))
        
        return np.mean(changes)
    
    def _analyze_head_pose(self, landmarks):
        """Analyze head position"""
        nose = landmarks[1]
        chin = landmarks[152]
        forehead = landmarks[10]
        
        return {
            'pitch': nose.y - chin.y,
            'yaw': nose.x - 0.5,
            'roll': forehead.x - nose.x
        }
    
    def _calculate_feature_vector(self, **data):
        """
        Calculate ML feature vector (20 features)
        """
        
        def safe_mean(arr):
            return float(np.mean(arr)) if len(arr) > 0 else 0.0
        
        def safe_std(arr):
            return float(np.std(arr)) if len(arr) > 0 else 0.0
        
        def safe_median(arr):
            return float(np.median(arr)) if len(arr) > 0 else 0.0
        
        # Calculate features
        features = [
            # 1. Duration
            data['duration'],
            
            # 2. Face detection rate
            (data['face_frames'] / data['analyzed_frames'] * 100) if data['analyzed_frames'] > 0 else 0,
            
            # 3-5. Eye contact metrics
            safe_mean(data['eye_contact_scores']),
            safe_std(data['eye_contact_scores']),
            safe_median(data['eye_contact_scores']),
            
            # 6-7. Gaze deviation
            safe_mean(data['gaze_deviations']),
            safe_std(data['gaze_deviations']),
            
            # 8-9. Blink metrics
            len(data['blink_events']),
            (len(data['blink_events']) / data['duration'] * 60) if data['duration'] > 0 else 0,
            
            # 10-12. Facial movement
            safe_mean(data['facial_movements']),
            safe_std(data['facial_movements']),
            safe_median(data['facial_movements']),
            
            # 13-15. Head pose
            safe_std([p[0] for p in data['head_poses']]) if data['head_poses'] else 0,  # pitch variance
            safe_std([p[1] for p in data['head_poses']]) if data['head_poses'] else 0,  # yaw variance
            safe_std([p[2] for p in data['head_poses']]) if data['head_poses'] else 0,  # roll variance
            
            # 16-18. Hand gestures
            safe_mean(data['hand_gestures']),
            safe_std(data['hand_gestures']),
            (sum(1 for x in data['hand_gestures'] if x > 0) / len(data['hand_gestures']) * 100) if data['hand_gestures'] else 0,
            
            # 19-20. Social engagement
            safe_mean(data['social_engagement']),
            safe_std(data['social_engagement'])
        ]
        
        return np.array(features)
    
    def analyze_video(self, video_path):
        """
        Full analysis with ML prediction
        (This will be used after training)
        """
        features = self.extract_features(video_path)
        
        # Load trained model and predict
        import joblib
        model_path = 'model/autism_video_model.pkl'
        
        if os.path.exists(model_path):
            model_data = joblib.load(model_path)
            model = model_data['model']
            scaler = model_data['scaler']
            
            # Scale features
            features_scaled = scaler.transform(features.reshape(1, -1))
            
            # Predict
            prediction = model.predict(features_scaled)[0]
            probability = model.predict_proba(features_scaled)[0]
            
            confidence = float(max(probability)) * 100
            
            result = {
                'prediction': 'Autism' if prediction == 1 else 'Typical',
                'confidence': round(confidence, 2),
                'autism_probability': round(float(probability[1]) * 100, 2),
                'typical_probability': round(float(probability[0]) * 100, 2),
                'model_accuracy': model_data.get('accuracy', 'N/A'),
                'features_analyzed': len(features)
            }
        else:
            result = {
                'error': 'Model not trained yet. Please train the model first.',
                'features_extracted': len(features)
            }
        
        return result