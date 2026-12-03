#chmod +x server1.sh
conda activate tesseract-env
python3 worker.py --config extra_worker.txt
python3 worker.py
python3 worker.py
