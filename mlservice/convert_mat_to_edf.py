#convert_mat_to_edf.py
import mne
import scipy.io as sio
import numpy as np
import os

# === Paths ===
MAT_PATH = r".\data\BCIAUT_P300\SBJ01\S01\Train\trainData.mat"
OUT_DIR = r".\data\BCIAUT_P300\SBJ01\S01\Train\edf_files"

os.makedirs(OUT_DIR, exist_ok=True)

# === Load the .mat file ===
mat = sio.loadmat(MAT_PATH)
data = mat['trainData']  # shape: channels x samples x trials

# === EEG channel names and sampling rate ===
ch_names = ['C3', 'Cz', 'C4', 'CPz', 'P3', 'Pz', 'P4', 'POz']
sfreq = 250  # Hz

# === Loop over all trials ===
for trial in range(data.shape[2]):
    data_event = data[:, :, trial]
    # Normalize to ±100 µV
    data_event = data_event / np.max(np.abs(data_event)) * 100
    
    # Create info for this trial
    info = mne.create_info(ch_names=ch_names, sfreq=sfreq, ch_types=['eeg']*len(ch_names))
    
    # Create RawArray
    raw = mne.io.RawArray(data_event, info)
    
    # Export EDF
    out_file = os.path.join(OUT_DIR, f"trainData_trial{trial}.edf")
    raw.export(out_file, fmt='edf', physical_range=(-200, 200), overwrite=True)


print(f"✅ EDF files successfully created at: {OUT_DIR}")
