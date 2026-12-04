"""SplashAlert - pressure sensor feasibility (linear wave theory).

Estimates how much pressure signal a surface wave produces at a submerged
sensor, and compares it with the resolution of the MS5837-02BA and -30BA.

Linear (Airy) wave theory: a surface wave of amplitude a and wavenumber k in
water of depth h gives a dynamic pressure amplitude at depth z below the
surface of
    p = rho * g * a * cosh(k (h - z)) / cosh(k h)
with k from the dispersion relation  w^2 = g k tanh(k h).
Short waves (ripples from wind/rain) fade quickly with depth; long waves
(from a body entering the pool) reach the sensor almost unchanged.
"""
import numpy as np
import matplotlib.pyplot as plt

RHO, G = 1000.0, 9.81          # fresh water, kg/m^3 and m/s^2
H = 1.5                        # pool depth used in Munta's simulation (m)
A = 0.01                       # reference wave amplitude: 1 cm
RES_02BA = 0.016 * 100         # 0.016 mbar -> Pa
RES_30BA = 0.2 * 100           # 0.2 mbar  -> Pa


def pressure_amplitude(wavelength, depth, a=A, h=H):
    k = 2 * np.pi / wavelength
    return RHO * G * a * np.cosh(k * (h - depth)) / np.cosh(k * h)


def period(wavelength, h=H):
    k = 2 * np.pi / wavelength
    return 2 * np.pi / np.sqrt(G * k * np.tanh(k * h))


if __name__ == "__main__":
    # Table for the report
    print("wavelength_m  period_s  p@10cm_Pa  p@20cm_Pa  p@30cm_Pa  (1 cm wave)")
    for lam in [0.05, 0.1, 0.3, 0.5, 1.0, 2.0, 3.0]:
        row = [pressure_amplitude(lam, d) for d in (0.10, 0.20, 0.30)]
        print(f"{lam:11.2f}  {period(lam):8.2f}  " +
              "  ".join(f"{p:9.2f}" for p in row))
    print(f"\nResolution: 02BA {RES_02BA:.1f} Pa, 30BA {RES_30BA:.0f} Pa")
    print(f"Static pressure of 20 cm water: {RHO*G*0.2:.0f} Pa")

    # Figure
    lam = np.logspace(np.log10(0.03), np.log10(4), 400)
    depths = [(0.10, "#257de0"), (0.20, "#f47230"), (0.30, "#00b894")]
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=200)
    for d, c in depths:
        p = pressure_amplitude(lam, d)
        ax.plot(lam, p, color=c, lw=2, label=f"Sensor {int(d*100)} cm deep")
        ax.annotate(f"{int(d*100)} cm", (1.6, pressure_amplitude(1.6, d)),
                    color="#191919", fontsize=8, xytext=(0, 5),
                    textcoords="offset points", ha="center")
    for r, name in [(RES_02BA, "MS5837-02BA resolution (1.6 Pa)"),
                    (RES_30BA, "MS5837-30BA resolution (20 Pa)")]:
        ax.axhline(r, color="#666666", lw=1, ls="--")
        ax.text(3.9, r * 1.15, name, ha="right", fontsize=8, color="#666666")
    ax.axvspan(0.03, 0.15, color="#000000", alpha=0.05)
    ax.text(0.034, 0.65, "short ripples\n(wind, rain)", fontsize=8, color="#666666")
    ax.set_xscale("log"); ax.set_yscale("log")
    from matplotlib.ticker import FuncFormatter
    fmt = FuncFormatter(lambda v, _: f"{v:g}")
    ax.xaxis.set_major_formatter(fmt); ax.yaxis.set_major_formatter(fmt)
    ax.set_xlim(0.03, 4); ax.set_ylim(0.5, 200)
    ax.set_xlabel("Surface wavelength (m)")
    ax.set_ylabel("Pressure signal at sensor (Pa)")
    ax.set_title("Pressure signal from a 1 cm surface wave (pool depth 1.5 m)",
                 fontsize=10, loc="left")
    ax.grid(True, which="major", color="#e6e6e6", lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="center right")
    fig.tight_layout()
    fig.savefig("pressure_vs_wavelength.png")
    print("saved pressure_vs_wavelength.png")
