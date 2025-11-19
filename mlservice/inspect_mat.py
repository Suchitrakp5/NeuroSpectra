# inspect_mat.py
import scipy.io as sio
import numpy as np
import pprint

MAT_PATH = r".\data\BCIAUT_P300\SBJ01\S01\Train\trainData.mat"

mat = sio.loadmat(MAT_PATH)
print("Keys in mat file:")
pprint.pprint([k for k in mat.keys() if not k.startswith("__")])

for k,v in mat.items():
    if k.startswith("__"): continue
    try:
        arr = v
        print(k, "type:", type(arr), "shape:", getattr(arr, "shape", None))
    except Exception as e:
        print("key", k, "error:", e)
