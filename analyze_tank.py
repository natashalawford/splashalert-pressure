import sys
import numpy as np
import matplotlib.pyplot as plt
from analyze_simulation import lowpass, RES_02BA

for path in sys.argv[1:]:
    d = np.genfromtxt(path, delimiter=",", names=True)
    t, p = d["time_s"], d["pressure_Pa"]
    fs = 1 / np.median(np.diff(t))
    pf = lowpass(p, fs)
    base = np.median(pf[: int(5 * fs)]) # first 5 s = still water
    dev = np.abs(pf - base).max()
    print(f"{path}: peak filtered change {dev:.1f} Pa "
          f"({dev / RES_02BA:.0f}x resolution)")
    plt.figure(figsize=(7, 3))
    plt.plot(t, p, color="#c9c9c9", lw=0.8, label="Raw")
    plt.plot(t, pf, color="#257de0", lw=2, label="Filtered (3 Hz)")
    plt.xlabel("Time (s)"); plt.ylabel("Pressure (Pa)")
    plt.title(path, fontsize=9, loc="left"); plt.legend(frameon=False, fontsize=8)
    plt.tight_layout(); plt.savefig(path.replace(".csv", ".png"), dpi=150)
    plt.close()
