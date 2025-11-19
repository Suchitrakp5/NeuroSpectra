import os
import numpy as np
import pandas as pd
import soundfile as sf

def extract_features(audio_path):
    """Extract features from audio file using soundfile"""
    try:
        # Load audio using soundfile instead of librosa
        y, sr = sf.read(audio_path)
        
        # Convert stereo to mono if needed
        if len(y.shape) > 1:
            y = np.mean(y, axis=1)
        
        duration = len(y) / sr
        
        # 1. RMS Energy
        rms = np.sqrt(np.mean(y**2))
        rms_energy = rms * 100
        
        # 2. Zero Crossing Rate
        zero_crossings = np.where(np.diff(np.sign(y)))[0]
        zcr = len(zero_crossings) / len(y)
        zcr_mean = zcr * 100
        
        # 3. Estimated Pitch
        estimated_pitch = zcr_mean * sr / 2
        
        # 4. Energy Variance (sliding window)
        window_size = int(sr * 0.1)  # 100ms windows
        energies = []
        for i in range(0, len(y) - window_size, window_size):
            window = y[i:i + window_size]
            window_energy = np.sqrt(np.mean(window**2))
            energies.append(window_energy)
        
        energy_variance = np.std(energies) * 100 if energies else 0
        
        # 5. Prosody Score
        prosody_score = min(100, energy_variance * 10)
        
        # 6. Pitch Variability
        pitch_variability = zcr_mean
        
        # 7. Pause Count (silence detection)
        threshold = rms * 0.1
        is_silent = np.abs(y) < threshold
        pause_count = 0
        in_pause = False
        
        for i in range(0, len(is_silent), int(sr * 0.01)):  # Check every 10ms
            if i < len(is_silent) and is_silent[i] and not in_pause:
                pause_count += 1
                in_pause = True
            elif i < len(is_silent) and not is_silent[i]:
                in_pause = False
        
        # 8. Speaking Rate
        speaking_rate = (len(y) / sr) / duration * 60 if duration > 0 else 0
        
        return {
            'RMS Energy': round(rms_energy, 2),
            'Estimated Pitch (Hz)': round(estimated_pitch, 2),
            'Zero Crossing Rate': round(zcr_mean, 4),
            'Prosody Score': round(prosody_score, 1),
            'Pitch Variability': round(pitch_variability, 2),
            'Pause Count': int(pause_count),
            'Energy Variance': round(energy_variance, 2),
            'Speaking Rate': round(speaking_rate, 1)
        }
    except Exception as e:
        print(f"Error: {e}")
        return None

def process_folder(input_folder, output_folder, label):
    """Process all audio files in a folder"""
    os.makedirs(output_folder, exist_ok=True)
    
    audio_extensions = ['.wav', '.mp3', '.m4a', '.ogg', '.flac']
    files = [f for f in os.listdir(input_folder) 
             if any(f.lower().endswith(ext) for ext in audio_extensions)]
    
    print(f"\nProcessing {len(files)} {label} files...")
    print("=" * 60)
    
    success_count = 0
    for i, filename in enumerate(files, 1):
        filepath = os.path.join(input_folder, filename)
        
        print(f"[{i}/{len(files)}] {filename}...", end=" ")
        
        features = extract_features(filepath)
        
        if features:
            # Create CSV
            df = pd.DataFrame({
                'Feature': list(features.keys()),
                'Value': list(features.values())
            })
            
            # Save CSV
            csv_filename = f"{label}_sample{i}.csv"
            csv_path = os.path.join(output_folder, csv_filename)
            df.to_csv(csv_path, index=False)
            
            print(f"✓ → {csv_filename}")
            success_count += 1
        else:
            print("✗ Failed")
    
    print("=" * 60)
    print(f"✅ {label}: {success_count}/{len(files)} files processed\n")
    return success_count

if __name__ == "__main__":
    print("=" * 60)
    print("NeuroSpectra - Batch Audio Feature Extraction")
    print("=" * 60)
    
    # Output folder for CSV files
    output_folder = "model/data/audio_features"
    os.makedirs(output_folder, exist_ok=True)
    
    total_processed = 0
    
    # Process autism samples
    autism_folder = "autism_audio"
    if os.path.exists(autism_folder):
        count = process_folder(autism_folder, output_folder, "autism")
        total_processed += count
    else:
        print(f"\n⚠ Warning: Folder '{autism_folder}' not found!")
        print(f"   Create it and add your autism audio files\n")
    
    # Process typical samples
    typical_folder = "typical_audio"
    if os.path.exists(typical_folder):
        count = process_folder(typical_folder, output_folder, "typical")
        total_processed += count
    else:
        print(f"\n⚠ Warning: Folder '{typical_folder}' not found!")
        print(f"   Create it and add your typical audio files\n")
    
    print("=" * 60)
    print(f"🎉 EXTRACTION COMPLETE!")
    print(f"Total CSV files created: {total_processed}")
    print(f"Location: {output_folder}")
    print("=" * 60)
    
    if total_processed >= 4:
        print("\n✅ You have enough data to train!")
        print("\nNext steps:")
        print("1. Run: python model\\train_audio_model.py")
        print("2. Run: python prediction_api.py")
        print("3. Upload audio in frontend → Get predictions!")
    else:
        print("\n⚠ Need at least 4 files (2 autism + 2 typical) to train")
        print("Add more audio files and run this script again")
    
    print("=" * 60)