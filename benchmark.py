from src.shared import CONFIG_PATH, PROJECT_DIR
from util.read_config import read_config
from util.report import generate_report

BENCHMARK_DIR = PROJECT_DIR / "results"

def _parse_log(log_path):
    workers = None
    ocr_duration_s = None

    for line in log_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("Worker Count:"):
            workers = int(line.split(":", 1)[1].strip())
        elif line.startswith("OCR Duration (s):"):
            ocr_duration_s = float(line.split(":", 1)[1].strip())

    if workers is None or ocr_duration_s is None:
        raise ValueError(f"Missing worker count or OCR duration in {log_path}")

    return workers, ocr_duration_s * 1000.0

def main():
    image_dir, _ = read_config(CONFIG_PATH)
    print(f"image_dir={image_dir}")

    runs = []
    for n in range(3):
        csv_path = BENCHMARK_DIR / f"ocr_{n+1}machines.csv"
        workers, time_ms = _parse_log(csv_path.with_suffix(".txt"))
        runs.append({
            "workers": workers,
            "time_ms": time_ms,
            "csv": csv_path,
        })

    runs.sort(key=lambda run: run["workers"])
    generate_report(runs=runs, data_dir=image_dir)


if __name__ == "__main__":
    main()
