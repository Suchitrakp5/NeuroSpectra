"""
Version-Agnostic Audio Analyzer for NeuroSpectra
Works with Python 3.8+ without dependency conflicts
NO LIBROSA - Pure NumPy + SciPy implementation
"""

import numpy as np
import struct
import os
import gc
from scipy import signal
from scipy.fft import fft, fftfreq
import warnings
warnings.filterwarnings('ignore')


class AudioAnalyzer:
    """Robust audio analyzer that works across Python versions"""

    def __init__(self, model_path=None):
        self.model = None
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)

    def load_model(self, model_path):
        """Load your trained model"""
        try:
            import joblib
            self.model = joblib.load(model_path)
            print(f"✅ Model loaded: {model_path}")
        except Exception as e:
            print(f"⚠️ Model loading failed: {e}")

    def read_wav_file(self, filepath):
        """
        Pure Python WAV reader - no external dependencies
        Returns: (audio_data, sample_rate, channels)
        """
        try:
            with open(filepath, 'rb') as f:
                # Read RIFF header
                riff = f.read(4)
                if riff != b'RIFF':
                    raise ValueError("Not a valid WAV file (missing RIFF header)")

                file_size = struct.unpack('<I', f.read(4))[0]
                wave = f.read(4)

                if wave != b'WAVE':
                    raise ValueError("Not a valid WAV file (missing WAVE header)")

                # Read fmt chunk
                fmt_chunk = f.read(4)
                if fmt_chunk != b'fmt ':
                    raise ValueError("Missing fmt chunk")

                fmt_size = struct.unpack('<I', f.read(4))[0]
                audio_format = struct.unpack('<H', f.read(2))[0]  # 1 = PCM
                channels = struct.unpack('<H', f.read(2))[0]
                sample_rate = struct.unpack('<I', f.read(4))[0]
                byte_rate = struct.unpack('<I', f.read(4))[0]
                block_align = struct.unpack('<H', f.read(2))[0]
                bits_per_sample = struct.unpack('<H', f.read(2))[0]

                # Skip extra format bytes if present
                if fmt_size > 16:
                    f.read(fmt_size - 16)

                # Find data chunk
                while True:
                    chunk_type = f.read(4)
                    if not chunk_type:
                        raise ValueError("No data chunk found")

                    chunk_size = struct.unpack('<I', f.read(4))[0]

                    if chunk_type == b'data':
                        break
                    else:
                        f.read(chunk_size)  # Skip this chunk

                # Read audio data
                audio_bytes = f.read(chunk_size)

                # Convert bytes to numpy array based on bit depth
                if bits_per_sample == 16:
                    audio_data = np.frombuffer(audio_bytes, dtype=np.int16)
                    audio_data = audio_data.astype(np.float32) / 32768.0
                elif bits_per_sample == 8:
                    audio_data = np.frombuffer(audio_bytes, dtype=np.uint8)
                    audio_data = (audio_data.astype(np.float32) - 128) / 128.0
                elif bits_per_sample == 24:
                    audio_data = []
                    for i in range(0, len(audio_bytes), 3):
                        sample = int.from_bytes(audio_bytes[i:i+3], byteorder='little', signed=True)
                        audio_data.append(sample)
                    audio_data = np.array(audio_data, dtype=np.float32) / 8388608.0
                elif bits_per_sample == 32:
                    audio_data = np.frombuffer(audio_bytes, dtype=np.int32)
                    audio_data = audio_data.astype(np.float32) / 2147483648.0
                else:
                    raise ValueError(f"Unsupported bit depth: {bits_per_sample}")

                # Convert stereo to mono
                if channels == 2:
                    audio_data = audio_data.reshape(-1, 2).mean(axis=1)
                elif channels > 2:
                    audio_data = audio_data.reshape(-1, channels).mean(axis=1)

                return audio_data, sample_rate, channels

        except Exception as e:
            raise Exception(f"WAV reading failed: {str(e)}")

    def extract_features(self, audio_path):
        """Extract comprehensive audio features for neurological analysis"""
        try:
            print(f"📖 Reading audio file...")
            audio_data, sample_rate, channels = self.read_wav_file(audio_path)
            print(f"✅ Audio loaded: {len(audio_data)} samples at {sample_rate}Hz")

            features = {}
            features.update(self._extract_time_domain_features(audio_data, sample_rate))
            features.update(self._extract_frequency_features(audio_data, sample_rate))
            features.update(self._extract_statistical_features(audio_data))
            features.update(self._extract_voice_quality_features(audio_data, sample_rate))
            features.update(self._extract_prosodic_features(audio_data, sample_rate))

            print(f"✅ Extracted {len(features)} features")
            return features

        except Exception as e:
            raise Exception(f"Feature extraction failed: {str(e)}")
        finally:
            if 'audio_data' in locals():
                del audio_data
            gc.collect()

    def _extract_time_domain_features(self, audio, sr):
        """Extract time-domain features"""
        features = {}
        features['energy'] = float(np.sum(audio ** 2))
        features['rms_energy'] = float(np.sqrt(np.mean(audio ** 2)))
        features['mean_amplitude'] = float(np.mean(np.abs(audio)))
        features['max_amplitude'] = float(np.max(np.abs(audio)))
        features['dynamic_range'] = float(np.max(audio) - np.min(audio))

        zero_crossings = np.where(np.diff(np.signbit(audio)))[0]
        features['zero_crossing_rate'] = float(len(zero_crossings) / len(audio))

        frame_length = int(0.025 * sr)
        hop_length = int(0.010 * sr)

        frames = [np.sum(audio[i:i + frame_length] ** 2)
                  for i in range(0, len(audio) - frame_length, hop_length)]

        if frames:
            features['energy_mean'] = float(np.mean(frames))
            features['energy_std'] = float(np.std(frames))
            features['energy_max'] = float(np.max(frames))
            features['energy_min'] = float(np.min(frames))
        else:
            features.update({'energy_mean': 0.0, 'energy_std': 0.0,
                             'energy_max': 0.0, 'energy_min': 0.0})

        features['duration'] = float(len(audio) / sr)
        return features

    def _extract_frequency_features(self, audio, sr):
        """Extract frequency-domain features"""
        features = {}
        n = len(audio)
        yf = fft(audio)
        xf = fftfreq(n, 1/sr)[:n//2]
        magnitude = np.abs(yf[:n//2])
        psd = magnitude ** 2 / n

        features['spectral_centroid'] = float(np.sum(xf * magnitude) / (np.sum(magnitude) + 1e-10))
        features['spectral_spread'] = float(np.sqrt(np.sum(((xf - features['spectral_centroid']) ** 2) * magnitude)
                                                    / (np.sum(magnitude) + 1e-10)))

        rolloff_idx = np.where(np.cumsum(magnitude) >= 0.85 * np.sum(magnitude))[0]
        features['spectral_rolloff'] = float(xf[rolloff_idx[0]]) if len(rolloff_idx) > 0 else 0.0

        features['spectral_flux'] = float(np.sum(np.diff(magnitude) ** 2))

        autocorr = np.correlate(audio, audio, mode='full')[len(audio):]
        min_period, max_period = int(sr / 500), int(sr / 50)
        if max_period < len(autocorr):
            peaks = signal.find_peaks(autocorr[min_period:max_period])[0]
            features['fundamental_frequency'] = float(sr / (peaks[0] + min_period)) if len(peaks) > 0 else 0.0
        else:
            features['fundamental_frequency'] = 0.0

        if features['fundamental_frequency'] > 0:
            f0 = features['fundamental_frequency']
            harmonics = []
            for h in range(1, 6):
                harm_freq = f0 * h
                if harm_freq < sr / 2:
                    idx = np.argmin(np.abs(xf - harm_freq))
                    harmonics.append(magnitude[idx])
            if harmonics:
                features['harmonic_mean'] = float(np.mean(harmonics))
                features['harmonic_ratio'] = float(harmonics[0] / (np.sum(harmonics) + 1e-10))
            else:
                features['harmonic_mean'] = 0.0
                features['harmonic_ratio'] = 0.0
        else:
            features['harmonic_mean'] = 0.0
            features['harmonic_ratio'] = 0.0

        for band_name, (low, high) in {'low': (0, 500), 'mid': (500, 2000), 'high': (2000, 8000)}.items():
            mask = (xf >= low) & (xf <= high)
            features[f'{band_name}_band_power'] = float(np.sum(psd[mask]))

        return features

    def _extract_statistical_features(self, audio):
        """Extract statistical features"""
        features = {
            'mean': float(np.mean(audio)),
            'std': float(np.std(audio)),
            'variance': float(np.var(audio)),
            'skewness': float(self._calculate_skewness(audio)),
            'kurtosis': float(self._calculate_kurtosis(audio))
        }
        for p in [25, 50, 75, 90]:
            features[f'percentile_{p}'] = float(np.percentile(audio, p))
        return features

    def _extract_voice_quality_features(self, audio, sr):
        """Extract voice quality indicators"""
        features = {}
        frame_length = int(0.025 * sr)
        hop_length = int(0.010 * sr)

        pitch_values = []
        for i in range(0, len(audio) - frame_length, hop_length):
            frame = audio[i:i + frame_length]
            autocorr = np.correlate(frame, frame, mode='full')[len(frame):]
            min_period, max_period = int(sr / 500), int(sr / 50)
            if max_period < len(autocorr):
                peaks = signal.find_peaks(autocorr[min_period:max_period])[0]
                if len(peaks) > 0:
                    pitch_values.append(sr / (peaks[0] + min_period))

        if len(pitch_values) > 1:
            pitch_values = np.array(pitch_values)
            features['pitch_mean'] = float(np.mean(pitch_values))
            features['pitch_std'] = float(np.std(pitch_values))
            features['jitter'] = float(np.mean(np.abs(np.diff(pitch_values))))
        else:
            features.update({'pitch_mean': 0.0, 'pitch_std': 0.0, 'jitter': 0.0})

        amplitude_values = [np.max(np.abs(audio[i:i + frame_length]))
                            for i in range(0, len(audio) - frame_length, hop_length)]
        features['shimmer'] = float(np.mean(np.abs(np.diff(amplitude_values)))) if len(amplitude_values) > 1 else 0.0
        return features

    def _extract_prosodic_features(self, audio, sr):
        """Extract prosodic features (rhythm, tempo)"""
        features = {}
        frame_length = int(0.025 * sr)
        hop_length = int(0.010 * sr)
        energy_threshold = np.mean(audio ** 2) * 0.1

        voiced_frames = sum(np.sum(audio[i:i + frame_length] ** 2) > energy_threshold
                            for i in range(0, len(audio) - frame_length, hop_length))
        total_frames = max(1, len(range(0, len(audio) - frame_length, hop_length)))
        features['speech_rate'] = float(voiced_frames / total_frames)
        features['pause_ratio'] = float(1 - features['speech_rate'])

        try:
            from scipy.signal import hilbert, medfilt
            envelope = np.abs(hilbert(audio))
            kernel_size = int(0.05 * sr) | 1
            envelope_smooth = medfilt(envelope, kernel_size=kernel_size)
            peaks = signal.find_peaks(envelope_smooth, distance=int(0.1 * sr))[0]
            features['tempo'] = float(len(peaks) / (len(audio) / sr)) if len(peaks) > 1 else 0.0
        except:
            features['tempo'] = 0.0

        return features

    def _calculate_skewness(self, data):
        mean, std = np.mean(data), np.std(data)
        return 0.0 if std == 0 else float(np.mean(((data - mean) / std) ** 3))

    def _calculate_kurtosis(self, data):
        mean, std = np.mean(data), np.std(data)
        return 0.0 if std == 0 else float(np.mean(((data - mean) / std) ** 4) - 3)

    def analyze(self, audio_path):
        """Complete analysis pipeline with scoring"""
        try:
            features = self.extract_features(audio_path)
            scores = self._calculate_scores(features)
            summary = self._generate_summary(scores, features)
            recommendations = self._generate_recommendations(scores, features)

            # Match Java DTO field names exactly
            result = {
                'voiceToneScore': scores['voice_tone'],
                'speechRhythmScore': scores['speech_rhythm'],
                'prosodyScore': scores['prosody'],
                'overallScore': scores['overall'],
                'summary': summary,
                'recommendations': recommendations,
                'analysisData': features,  # Changed from 'features'
                'detailedAnalysis': features  # Added this field
            }

            if self.model:
                try:
                    feature_vector = self._prepare_feature_vector(features)
                    prediction = self.model.predict([feature_vector])[0]

                    if hasattr(self.model, 'predict_proba'):
                        probabilities = self.model.predict_proba([feature_vector])[0]
                        result['probabilities'] = {
                            f'class_{i}': float(prob)
                            for i, prob in enumerate(probabilities)
                        }

                    result['prediction'] = str(prediction)
                    result['model_used'] = True
                except Exception as e:
                    print(f"⚠️ Prediction failed: {e}")
                    result['model_used'] = False
            else:
                result['model_used'] = False

            return result

        except Exception as e:
            return {
                'success': False, 
                'error': str(e),
                'voiceToneScore': 0.0,
                'speechRhythmScore': 0.0,
                'prosodyScore': 0.0,
                'overallScore': 0.0,
                'summary': f'Analysis failed: {str(e)}',
                'recommendations': [],
                'analysisData': {},
                'detailedAnalysis': {}
            }

    def _calculate_scores(self, features):
        """Calculate clinical scores from features (0-100 scale)"""
        pitch_mean = features.get('pitch_mean', 0)
        pitch_std = features.get('pitch_std', 0)
        jitter = features.get('jitter', 0)
        shimmer = features.get('shimmer', 0)

        pitch_score = min(100, max(0, (pitch_mean - 80) / 220 * 100))
        stability_score = max(0, 100 - (jitter * 10 + shimmer * 100))
        voice_tone = (pitch_score * 0.6 + stability_score * 0.4)

        speech_rate = features.get('speech_rate', 0.5)
        tempo = features.get('tempo', 0)
        rate_score = 100 - abs(speech_rate - 0.7) * 200
        rate_score = max(0, min(100, rate_score))
        tempo_score = min(100, tempo * 20) if tempo > 0 else 50
        speech_rhythm = (rate_score * 0.6 + tempo_score * 0.4)

        energy_std = features.get('energy_std', 0)
        spectral_flux = features.get('spectral_flux', 0)
        dynamic_range = features.get('dynamic_range', 0)

        energy_variation = min(100, energy_std * 10000)
        spectral_variation = min(100, spectral_flux / 1000000)
        dynamic_score = min(100, dynamic_range * 50)
        prosody = (energy_variation * 0.4 + spectral_variation * 0.3 + dynamic_score * 0.3)

        overall = (voice_tone * 0.35 + speech_rhythm * 0.35 + prosody * 0.30)

        return {
            'voice_tone': round(max(0, min(100, voice_tone)), 1),
            'speech_rhythm': round(max(0, min(100, speech_rhythm)), 1),
            'prosody': round(max(0, min(100, prosody)), 1),
            'overall': round(max(0, min(100, overall)), 1)
        }

    def _generate_summary(self, scores, features):
        """Generate clinical summary"""
        overall = scores['overall']
        if overall >= 80:
            description = "Speech patterns show strong typical development characteristics."
        elif overall >= 65:
            description = "Speech patterns are generally within typical ranges with minor variations."
        elif overall >= 50:
            description = "Speech patterns show some atypical characteristics that may warrant monitoring."
        else:
            description = "Speech patterns show several atypical characteristics that may benefit from professional evaluation."

        duration = features.get('duration', 0)
        pitch = features.get('pitch_mean', 0)
        rate = features.get('speech_rate', 0)

        summary = f"{description} The {duration:.1f}-second sample shows "
        details = []
        if scores['voice_tone'] < 60:
            details.append("some pitch irregularities")
        if scores['speech_rhythm'] < 60:
            details.append("atypical speech timing")
        if scores['prosody'] < 60:
            details.append("limited prosodic variation")

        if details:
            summary += ", ".join(details) + ". "
        else:
            summary += "typical voice characteristics. "

        summary += f"Average pitch: {pitch:.0f} Hz. "
        summary += f"Speech rate index: {rate:.2f}."
    
        return summary

    def _generate_recommendations(self, scores, features):
        """Generate clinical recommendations"""
        recommendations = []
        
        # Voice tone recommendations
        if scores['voice_tone'] < 70:
            pitch_std = features.get('pitch_std', 0)
            if pitch_std > 50:
                recommendations.append("Practice sustaining vowel sounds at a consistent pitch to improve vocal stability.")
            else:
                recommendations.append("Work on pitch variation exercises to develop more expressive vocal tone.")
            
            jitter = features.get('jitter', 0)
            if jitter > 5:
                recommendations.append("Consider voice therapy to reduce vocal tremor and improve voice quality.")
        
        # Speech rhythm recommendations
        if scores['speech_rhythm'] < 70:
            speech_rate = features.get('speech_rate', 0)
            if speech_rate < 0.5:
                recommendations.append("Practice speaking with fewer and shorter pauses to improve speech flow.")
            elif speech_rate > 0.8:
                recommendations.append("Work on slowing down speech rate and adding appropriate pauses.")
            
            recommendations.append("Try rhythm-based activities like singing or rhyming to improve speech timing.")
        
        # Prosody recommendations
        if scores['prosody'] < 70:
            recommendations.append("Practice reading stories with varied emotional expression to enhance prosody.")
            recommendations.append("Engage in activities that require emphasis and intonation changes.")
            
            energy_std = features.get('energy_std', 0)
            if energy_std < 0.01:
                recommendations.append("Work on varying volume and intensity when speaking to add expressiveness.")
        
        # Overall recommendations
        if scores['overall'] < 65:
            recommendations.append("Consider consultation with a speech-language pathologist for comprehensive evaluation.")
            recommendations.append("Regular practice with structured speech exercises may be beneficial.")
        
        # General positive reinforcement
        if scores['overall'] >= 75:
            recommendations.append("Continue current speech development activities - progress is strong!")
        
        # If recording is too short
        duration = features.get('duration', 0)
        if duration < 2:
            recommendations.append("For more accurate assessment, try recording a longer speech sample (3-5 seconds minimum).")
        
        # Ensure we have at least some recommendations
        if not recommendations:
            recommendations.append("Speech patterns are within typical ranges. Continue monitoring development.")
            recommendations.append("Encourage varied speaking activities to maintain speech development.")
        
        return recommendations
        
    def _prepare_feature_vector(self, features):
            """Prepare feature vector for model prediction"""
            expected_features = [
                'energy', 'rms_energy', 'mean_amplitude', 'max_amplitude',
                'dynamic_range', 'zero_crossing_rate', 'energy_mean', 'energy_std',
                'spectral_centroid', 'spectral_spread', 'spectral_rolloff',
                'fundamental_frequency', 'pitch_mean', 'pitch_std', 'jitter', 'shimmer',
                'speech_rate', 'tempo'
            ]
            
            feature_vector = []
            for feat in expected_features:
                feature_vector.append(features.get(feat, 0.0))
            
            return np.array(feature_vector)