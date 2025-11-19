"""
Test the trained autism detection model with improved error handling
"""

import os
import glob
import joblib
import numpy as np
from model.video_analyzer import VideoAnalyzer

def list_available_videos():
    """List all available test videos"""
    print("\n📹 Available videos:")
    print("-" * 60)
    
    autism_videos = glob.glob('data/videos/autism_videos/*.mp4')
    typical_videos = glob.glob('data/videos/typical_videos/*.mp4')
    
    if autism_videos:
        print("\n🔴 Autism videos:")
        for i, video in enumerate(autism_videos[:5], 1):
            print(f"   {i}. {os.path.basename(video)}")
        if len(autism_videos) > 5:
            print(f"   ... and {len(autism_videos) - 5} more")
    
    if typical_videos:
        print("\n🟢 Typical videos:")
        for i, video in enumerate(typical_videos[:5], 1):
            print(f"   {i}. {os.path.basename(video)}")
        if len(typical_videos) > 5:
            print(f"   ... and {len(typical_videos) - 5} more")
    
    print("\n" + "-" * 60)
    
    return autism_videos + typical_videos

def test_single_video(video_path):
    """Test model on a single video"""
    
    print("\n" + "="*60)
    print("🧪 TESTING AUTISM DETECTION MODEL")
    print("="*60)
    print(f"\nVideo: {os.path.basename(video_path)}")
    print(f"Path: {video_path}\n")
    
    # Check if model exists
    if not os.path.exists('model/autism_video_model.pkl'):
        print("❌ Error: Model not found!")
        print("Please train the model first: python train_video_model.py")
        return
    
    # Check if video exists
    if not os.path.exists(video_path):
        print(f"❌ Error: Video not found at: {video_path}\n")
        list_available_videos()
        return
    
    # Load model
    print("📦 Loading trained model...")
    model_data = joblib.load('model/autism_video_model.pkl')
    model = model_data['model']
    scaler = model_data['scaler']
    accuracy = model_data['accuracy']
    
    print(f"✅ Model loaded (Accuracy: {accuracy*100:.2f}%)\n")
    
    # Extract features
    print("🔍 Analyzing video...")
    analyzer = VideoAnalyzer()
    features = analyzer.extract_features(video_path)
    
    if features is None:
        print("❌ Error: Failed to extract features from video")
        return
    
    # Scale features
    features_scaled = scaler.transform(features.reshape(1, -1))
    
    # Predict
    prediction = model.predict(features_scaled)[0]
    probabilities = model.predict_proba(features_scaled)[0]
    
    # Results
    print("\n" + "="*60)
    print("📊 RESULTS")
    print("="*60)
    print(f"\n🎯 Prediction: {['TYPICAL', 'AUTISM'][prediction]}")
    print(f"\n📈 Probabilities:")
    print(f"   Typical: {probabilities[0]*100:.2f}%")
    print(f"   Autism:  {probabilities[1]*100:.2f}%")
    print(f"\n💯 Confidence: {max(probabilities)*100:.2f}%")
    print(f"\n" + "="*60 + "\n")
    
    return {
        'prediction': ['Typical', 'Autism'][prediction],
        'typical_probability': round(float(probabilities[0]) * 100, 2),
        'autism_probability': round(float(probabilities[1]) * 100, 2),
        'confidence': round(float(max(probabilities)) * 100, 2)
    }

def test_multiple_videos(video_folder):
    """Test model on multiple videos in a folder"""
    videos = glob.glob(os.path.join(video_folder, "*.mp4"))
    
    if not videos:
        print(f"❌ No videos found in: {video_folder}")
        return
    
    print(f"\n🎬 Testing {len(videos)} videos from: {video_folder}\n")
    
    results = []
    for video in videos:
        result = test_single_video(video)
        if result:
            results.append({
                'video': os.path.basename(video),
                **result
            })
    
    # Summary
    if results:
        print("\n" + "="*60)
        print("📊 SUMMARY OF ALL TESTS")
        print("="*60)
        for r in results:
            print(f"\n{r['video']}:")
            print(f"  → {r['prediction']} ({r['confidence']}% confidence)")

if __name__ == "__main__":
    import sys
    
    # If no arguments, show available videos
    if len(sys.argv) == 1:
        print("\n" + "="*60)
        print("🎯 AUTISM DETECTION MODEL - TEST SCRIPT")
        print("="*60)
        
        available_videos = list_available_videos()
        
        if available_videos:
            print("\n📋 Usage examples:")
            print(f'  python test_video_model.py "{available_videos[0]}"')
            print(f'  python test_video_model.py "data/videos/autism_videos"')
            print(f'  python test_video_model.py "data/videos/typical_videos"')
        else:
            print("\n❌ No videos found in data/videos/")
        print("\n")
    
    # Test single video or folder
    elif len(sys.argv) > 1:
        path = sys.argv[1]
        
        # Normalize path for Windows
        path = path.replace('/', os.sep).replace('\\', os.sep)
        
        if os.path.isfile(path):
            test_single_video(path)
        elif os.path.isdir(path):
            test_multiple_videos(path)
        else:
            print(f"❌ Path not found: {path}\n")
            list_available_videos()