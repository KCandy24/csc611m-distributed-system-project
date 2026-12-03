#chmod +x bench_master.sh
# conda activate tesseract-env
python3 master.py --config configs/ubuntu_master.txt --output results/ocr_3machines.csv
python3 master.py --output results/ocr_2machines.csv
python3 master.py --output results/ocr_1machines.csv
python3 util/benchmark.py
