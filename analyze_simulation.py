"""Analyze the DualSPHysics pressure probe (data from Muntasir's 2D simulation).

Probe at (2.5, 0, 1.3) m, about 20 cm below the surface, 2.5 m from the impact.
Steps: load -> baseline before impact -> low-pass filter (removes SPH particle
noise and keeps wave-band content) -> summary numbers -> figure.

The same filter will be reused on the tank-test data.
"""
import sys
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, filtfilt, lfilter

RES_02BA = 1.6 # Pa, MS5837-02BA resolution (0.016 mbar)
CUTOFF_HZ = 3.0 # entry waves are ~0.5-2 Hz; SPH noise is broadband


def load_dualsphysics(path):
    d = np.genfromtxt(path, delimiter=";", skip_header=4)
    return d[:, 1], d[:, 2]          # time (s), pressure (Pa)


def lowpass(p, fs, cutoff=CUTOFF_HZ, order=4):
    b, a = butter(order, cutoff / (fs / 2))
    return filtfilt(b, a, p)


def summarize(t, p, t_impact=None, thresh_pa=500.0):
    fs = 1 / np.median(np.diff(t))
    pf = lowpass(p, fs)
    if t_impact is None: # first sample that jumps far from start
        t_impact = t[np.argmax(np.abs(p - p[0]) > 3000)]
    pre = t < t_impact
    base, base_sd = p[pre].mean(), p[pre].std()
    dev = pf - pf[pre].mean()
    # Detection delay must use a causal (real-time) filter, like the device would
    b, a = butter(4, CUTOFF_HZ / (fs / 2))
    pc = lfilter(b, a, p - p[0]) + p[0]
    i_det = np.argmax(np.abs(pc - pc[pre].mean()) > thresh_pa)
    late = t >= 2.5
    late_osc = pf[late] - pf[late].mean()
    out = dict(fs=fs, t_impact=t_impact, baseline=base, baseline_sd=base_sd,
               raw_min=p.min(), raw_max=p.max(),
               filt_peak_dev=np.abs(dev[~pre]).max(),
               t_detect=t[i_det], late_mean=pf[late].mean(),
               late_p2p=late_osc.max() - late_osc.min(),
               late_amp=np.abs(late_osc).max())
    return out, pf


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/PoolPressure_Press.csv"
    t, p = load_dualsphysics(path)
    s, pf = summarize(t, p)
    print(f"Sampling rate            : {s['fs']:.0f} Hz")
    print(f"Impact at probe          : {s['t_impact']:.2f} s")
    print(f"Baseline before impact   : {s['baseline']:.0f} Pa (sd {s['baseline_sd']:.0f} Pa)")
    print(f"Expected rho*g*0.20 m    : {1000*9.81*0.20:.0f} Pa")
    print(f"Raw min / max            : {s['raw_min']:.0f} / {s['raw_max']:.0f} Pa")
    print(f"Filtered peak deviation  : {s['filt_peak_dev']:.0f} Pa "
          f"({s['filt_peak_dev']/RES_02BA:.0f}x 02BA resolution)")
    print(f"Real-time filter > 500 Pa : {s['t_detect']:.2f} s "
          f"({s['t_detect']-s['t_impact']:.2f} s after impact)")
    print(f"Late (2.5-5 s) mean      : {s['late_mean']:.0f} Pa")
    print(f"Late oscillation p2p     : {s['late_p2p']:.0f} Pa "
          f"({s['late_amp']/RES_02BA:.0f}x resolution, amplitude)")

    fig, ax = plt.subplots(figsize=(7.5, 3.8), dpi=200)
    ax.plot(t, p / 1000, color="#c9c9c9", lw=0.8, label="Raw simulation output")
    ax.plot(t, pf / 1000, color="#257de0", lw=2, label=f"Low-pass filtered ({CUTOFF_HZ:g} Hz)")
    ax.axhline(s["baseline"] / 1000, color="#666666", lw=1, ls="--")
    ax.text(4.95, s["baseline"] / 1000 - 0.9, "Still-water baseline (2.0 kPa)",
            ha="right", fontsize=8, color="#666666")
    ax.axvline(s["t_impact"], color="#666666", lw=1, ls=":")
    ax.text(s["t_impact"] + 0.05, 14.5, "First change at probe", fontsize=8, color="#666666")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Pressure at probe (kPa)")
    ax.set_title("Simulated pressure 20 cm deep, 2.5 m from the entry (2D DualSPHysics)",
                 fontsize=10, loc="left")
    ax.set_xlim(0, 5)
    ax.grid(True, color="#e6e6e6", lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig("simulation_pressure_filtered.png")
    print("saved simulation_pressure_filtered.png !")