# SplashAlert – pressure sensor feasibility

Natasha Lawford, ECSE 458D1 Group 6.

Scripts for deciding whether an underwater pressure sensor (MS5837-02BA)
should be kept as SplashAlert's second sensor.

| File | What it does | Status |
| --- | --- | --- |
| `pressure_feasibility.py` | Linear wave theory: pressure signal at the sensor vs. wavelength and depth, compared with the 02BA and 30BA resolution | Done |
| `analyze_simulation.py` | Filters and summarizes the pressure probe from the team's 2D DualSPHysics simulation (simulation by Muntasir Zaman) | Done |
| `log_pressure.py` | Logs the sensor on a Raspberry Pi at 20 Hz to CSV | Written, to be tested when the sensor arrives |
| `analyze_tank.py` | Plots and summarizes tank recordings with the same filter | Written, to be used on tank data |

## To Run
```
pip install numpy scipy matplotlib
python3 pressure_feasibility.py
python3 analyze_simulation.py data/PoolPressure_Press.csv
```

## Planned tank tests (winter break)
Sensor sealed with aquarium silicone, about 20 cm deep in a tank.
3 repeats of 60 s each: still water, 2 L bottle dropped near the sensor,
dropped at the far side, fan blowing on the surface, small hand ripples.