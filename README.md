# CSC611M MP2 distributed OCR pipeline

The master reads PNGs from `data/dataset` and sends them to workers over TCP.
Each worker requests an image, converts it to grayscale, applies a 3×3 median
filter, and runs Tesseract with the bundled English model. Workers send the
recognized text and their processing time back to the master. The master writes
one CSV row per image, ordered by image ID.

## Setup

Run the commands from the project directory on each machine. The Conda
environment in [env.yaml](env.yaml) includes Python 3.13, Tesseract, and the
Python dependencies. Create it once on each machine that needs it.

```sh
conda env create -f env.yaml
```

Activate the environment in each terminal you use to run MP2.

```sh
conda activate tesseract-env
```

## Run on CCS Cloud

Open a Proxmox console for each container you plan to use. In the group setup,
`server0` is the master and `server1` and `server2` are workers. On another
deployment, set `master_host` in the worker config to the master address that
those workers can reach. Each worker config in the examples starts one OCR
process.

### One or two cloud workers

Start the master on `server0`.

```sh
python master.py --output "results/ocr_cloud_$(date +%Y%m%d_%H%M%S).csv"
```

When the master shows it is listening on port `5001`, run this on `server1`.
For a two-worker run, launch the same command on `server2` right away.

```sh
python worker.py
```

Use one cloud worker for the benchmark baseline. Use both cloud workers for
the standard MP2 setup, which has three nodes including the master.

### Three workers, including a laptop

Start the master on `server0` with the port `8080` config.

```sh
python master.py --config configs/ubuntu_master.txt --output "results/ocr_mixed_$(date +%Y%m%d_%H%M%S).csv"
```

After the master starts listening, run this on `server1` and `server2` in
their Proxmox consoles. The config uses the master's private address and port
`8080`.

```sh
python worker.py --config configs/extra_worker.txt
```

From the project directory on the laptop, run this as the third worker. In the
group setup, the public port `40304` in this config forwards to `server0` on
port `8080`. The config also works on macOS.

```sh
python worker.py --config configs/fedora_worker.txt
```

Launch all three workers close together so each has time to process images.
The mixed run uses four nodes including the master.

## Output and recovery

Check the master console for `Saved 100 OCR results` and the expected worker
count when using the bundled dataset. The CSV contains `id`, `filename`,
`text`, and `time_ms`. The master saves a timing log with the same basename
and a `.txt` extension. The log records the image count, batch duration, and
worker connections that returned results.

To demonstrate recovery, start a fresh two-worker run and stop one worker
while it has an image in progress. Look for `Requeued` in the master console.
Check that the surviving worker finishes the batch and that the CSV contains
each input filename exactly once. After the batch completes, the master tells
the connected workers to shut down.

## Benchmark report

For each run, record the number of worker nodes and use one worker node as the
baseline. Speedup is the baseline time divided by the run time. Efficiency is
speedup divided by the number of worker nodes. The timings in the logs cover
the batch from the first task assignment to the last accepted result. Label the
laptop run as a mixed setup when comparing it with the cloud-only runs.

From the master checkout, `python benchmark.py` reads these completed runs in
`results/`. Each CSV needs a matching `.txt` log with the same basename.

| Run | CSV filename |
| --- | --- |
| One worker | `ocr_1machines.csv` |
| Two workers | `ocr_2machines.csv` |
| Three workers | `ocr_3machines.csv` |

Timestamped runs are saved under separate names. To report on those runs, copy
the selected CSV and log pairs to the filenames above in the checkout where you
want to generate the report. The script uses the worker connection count from
the logs. In the runs above, each worker node starts one OCR process.

Open `results/benchmark_report.html` in a browser after copying it from
`server0`. The report shows timing, speedup, efficiency, and exact-word
accuracy. It compares each OCR result with the expected word in
`data/dataset/labels.txt` and highlights mismatches.
