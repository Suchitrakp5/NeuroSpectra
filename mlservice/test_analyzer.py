"""
Test script for the version-agnostic audio analyzer
Run this to verify everything works correctly
"""

import sys
import os
import time
import numpy as np
import struct

def create_test_wav(filename="test_audio.wav", duration=2, frequency=440, sample_rate=16000):
    """
    Create a test WAV file with a sine wave
    """
    print(f"🎵 Creating test audio file: {filename}")
    
    # Generate sine wave
    t = np.linspace(0, duration, int(sample_rate * duration))
    audio_data = np.sin(2 * np.pi * frequency * t)
    
    # Add some variation (simulate voice-like characteristics)
    audio_data = audio_data * (0.5 + 0.5 * np.sin(2 * np.pi * 2 * t))
    
    # Convert to 16-bit integers
    audio_data = (audio_data * 32767).astype(np.int16)
    
    # Write WAV file
    with open(filename, 'wb') as f:
        # RIFF header
        f.write(b'RIFF')
        file_size = 36 + len(audio_data) * 2
        f.write(struct.pack('<I', file_size))
        f.write(b'WAVE')
        
        # fmt chunk
        f.write(b'fmt ')
        f.write(struct.pack('<I', 16))  # Chunk size
        f.write(struct.pack('<H', 1))   # Audio format (PCM)
        f.write(struct.pack('<H', 1))   # Channels (mono)
        f.write(struct.pack('<I', sample_rate))  # Sample rate
        f.write(struct.pack('<I', sample_rate * 2))  # Byte rate
        f.write(struct.pack('<H', 2))   # Block align
        f.write(struct.pack('<H', 16))  # Bits per sample
        
        # data chunk
        f.write(b'data')
        f.write(struct.pack('<I', len(audio_data) * 2))
        f.write(audio_data.tobytes())
    
    print(f"✅ Created {filename} ({len(audio_data)} samples, {duration}s)")
    return filename


def test_audio_reading():
    """Test 1: Audio file reading"""
    print("\n" + "="*60)
    print("TEST 1: Audio File Reading")
    print("="*60)
    
    try:
        from model.audio_analyzer import AudioAnalyzer
        
        analyzer = AudioAnalyzer()
        test_file = create_test_wav("test_read.wav", duration=1)
        
        audio_data, sr, channels = analyzer.read_wav_file(test_file)
        
        print(f"✅ Successfully read audio file")
        print(f"   Samples: {len(audio_data)}")
        print(f"   Sample rate: {sr} Hz")
        print(f"   Channels: {channels}")
        print(f"   Duration: {len(audio_data)/sr:.2f} seconds")
        print(f"   Data type: {audio_data.dtype}")
        print(f"   Value range: [{audio_data.min():.3f}, {audio_data.max():.3f}]")
        
        # Cleanup
        os.remove(test_file)
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_feature_extraction():
    """Test 2: Feature extraction"""
    print("\n" + "="*60)
    print("TEST 2: Feature Extraction")
    print("="*60)
    
    try:
        from model.audio_analyzer import AudioAnalyzer
        
        analyzer = AudioAnalyzer()
        test_file = create_test_wav("test_features.wav", duration=2, frequency=220)
        
        start_time = time.time()
        features = analyzer.extract_features(test_file)
        extraction_time = time.time() - start_time
        
        print(f"✅ Feature extraction successful")
        print(f"   Time taken: {extraction_time:.3f} seconds")
        print(f"   Features extracted: {len(features)}")
        print(f"\n📊 Sample features:")
        
        # Display some key features
        important_features = [
            'duration', 'energy', 'fundamental_frequency', 
            'pitch_mean', 'jitter', 'shimmer', 'speech_rate'
        ]
        
        for feat in important_features:
            if feat in features:
                print(f"   {feat:25s}: {features[feat]:.4f}")
        
        # Cleanup
        os.remove(test_file)
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_full_analysis():
    """Test 3: Full analysis pipeline"""
    print("\n" + "="*60)
    print("TEST 3: Full Analysis Pipeline")
    print("="*60)
    
    try:
        from model.audio_analyzer import AudioAnalyzer
        
        analyzer = AudioAnalyzer()  # Without model
        test_file = create_test_wav("test_analysis.wav", duration=3, frequency=180)
        
        start_time = time.time()
        result = analyzer.analyze(test_file)
        analysis_time = time.time() - start_time
        
        if result['success']:
            print(f"✅ Full analysis successful")
            print(f"   Time taken: {analysis_time:.3f} seconds")
            print(f"   Features: {result['feature_count']}")
            print(f"   Model used: {result['model_used']}")
            
            # Show feature categories
            features = result['features']
            
            categories = {
                'Time Domain': ['energy', 'rms_energy', 'zero_crossing_rate'],
                'Frequency': ['spectral_centroid', 'fundamental_frequency'],
                'Voice Quality': ['pitch_mean', 'jitter', 'shimmer'],
                'Prosodic': ['speech_rate', 'tempo']
            }
            
            print(f"\n📊 Feature samples by category:")
            for category, feat_list in categories.items():
                print(f"\n   {category}:")
                for feat in feat_list:
                    if feat in features:
                        print(f"      {feat:25s}: {features[feat]:.4f}")
        else:
            print(f"❌ Analysis failed: {result.get('error')}")
            return False
        
        # Cleanup
        os.remove(test_file)
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_different_formats():
    """Test 4: Different audio formats"""
    print("\n" + "="*60)
    print("TEST 4: Different Audio Characteristics")
    print("="*60)
    
    try:
        from model.audio_analyzer import AudioAnalyzer
        
        analyzer = AudioAnalyzer()
        
        test_cases = [
            ("Low frequency", 1, 100),
            ("Mid frequency", 1, 300),
            ("High frequency", 1, 800),
        ]
        
        for name, duration, freq in test_cases:
            test_file = f"test_{name.replace(' ', '_')}.wav"
            create_test_wav(test_file, duration=duration, frequency=freq)
            
            result = analyzer.analyze(test_file)
            
            if result['success']:
                f0 = result['features'].get('fundamental_frequency', 0)
                print(f"✅ {name:20s}: F0={f0:.1f} Hz (expected ~{freq} Hz)")
            else:
                print(f"❌ {name:20s}: Failed")
            
            os.remove(test_file)
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_file_cleanup():
    """Test 5: File handling and cleanup"""
    print("\n" + "="*60)
    print("TEST 5: File Handling & Cleanup")
    print("="*60)
    
    try:
        from model.audio_analyzer import AudioAnalyzer
        
        analyzer = AudioAnalyzer()
        test_file = create_test_wav("test_cleanup.wav", duration=1)
        
        # Analyze
        result = analyzer.analyze(test_file)
        
        # Try to delete immediately (should work now)
        try:
            os.remove(test_file)
            print("✅ File cleanup successful")
            print("   No file locking issues detected")
            return True
        except PermissionError:
            print("❌ File is still locked after analysis")
            print("   File cleanup issue detected")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_python_version_compatibility():
    """Test 6: Python version compatibility"""
    print("\n" + "="*60)
    print("TEST 6: Python Version Compatibility")
    print("="*60)
    
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    
    # Check for problematic imports
    problematic_modules = ['aifc', 'audioread', 'librosa', 'soundfile', 'pydub']
    
    print(f"\n📦 Checking for problematic dependencies:")
    for module in problematic_modules:
        try:
            __import__(module)
            print(f"   ⚠️  {module:15s}: INSTALLED (not used in our solution)")
        except ImportError:
            print(f"   ✅ {module:15s}: Not installed (good!)")
    
    # Check required modules
    required_modules = ['numpy', 'scipy', 'fastapi']
    
    print(f"\n📦 Checking required dependencies:")
    all_present = True
    for module in required_modules:
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', 'unknown')
            print(f"   ✅ {module:15s}: {version}")
        except ImportError:
            print(f"   ❌ {module:15s}: NOT INSTALLED")
            all_present = False
    
    return all_present


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 NEUROSPECTRA AUDIO ANALYZER TEST SUITE")
    print("="*60)
    
    tests = [
        ("Python Version Check", test_python_version_compatibility),
        ("Audio Reading", test_audio_reading),
        ("Feature Extraction", test_feature_extraction),
        ("Full Analysis", test_full_analysis),
        ("Different Formats", test_different_formats),
        ("File Cleanup", test_file_cleanup),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}  {test_name}")
    
    print("="*60)
    print(f"Results: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n🎉 All tests passed! Your setup is ready.")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the output above.")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)