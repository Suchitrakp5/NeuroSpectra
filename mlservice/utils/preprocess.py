import numpy as np
import mne
from scipy.signal import welch
from scipy.stats import skew, kurtosis
from antropy import sample_entropy

def load_edf(file_path, resample_sfreq=250):
    raw = mne.io.read_raw_edf(file_path, preload=True, verbose=False)
    raw.pick_types(eeg=True)
    raw.resample(resample_sfreq, verbose=False)
    raw.filter(1, 40, verbose=False)
    return raw

def extract_features_from_raw(raw):
    data = raw.get_data()
    sfreq = int(raw.info['sfreq'])
    feats = []

    for ch_data in data:
        freqs, psd = welch(ch_data, fs=sfreq, nperseg=128)
        delta = np.mean(psd[(freqs >= 0.5) & (freqs < 4)])
        theta = np.mean(psd[(freqs >= 4) & (freqs < 8)])
        alpha = np.mean(psd[(freqs >= 8) & (freqs < 13)])
        beta = np.mean(psd[(freqs >= 13) & (freqs < 30)])
        gamma = np.mean(psd[(freqs >= 30) & (freqs <= 45)])

        stats = [
            np.mean(ch_data), np.std(ch_data), skew(ch_data), kurtosis(ch_data),
            np.percentile(ch_data, 25), np.percentile(ch_data, 75),
            sample_entropy(ch_data)
        ]
        feats.extend([delta, theta, alpha, beta, gamma] + stats)

    return [np.array(feats)]
