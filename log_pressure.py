import csv
import os
import sys
import time
import ms5837

RATE_HZ = 20


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "test"
    duration = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
    sensor = ms5837.MS5837_02BA()
    if not sensor.init():
        sys.exit("Sensor not found: check wiring and that I2C is enabled.")
    os.makedirs("data", exist_ok=True)
    path = f"data/tank_{label}.csv"
    period = 1.0 / RATE_HZ
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_s", "pressure_Pa", "temp_C"])
        t0 = time.monotonic()
        nxt = t0
        while (now := time.monotonic()) - t0 < duration:
            if sensor.read(ms5837.OSR_8192):
                w.writerow([f"{now - t0:.3f}", f"{sensor.pressure() * 100:.2f}",
                            f"{sensor.temperature():.2f}"])
            nxt += period
            time.sleep(max(0.0, nxt - time.monotonic()))
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
