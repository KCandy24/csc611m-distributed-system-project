#chmod +x server2.sh
conda activate tesseract-env
python3 worker.py --config extra_worker.txt
python3 worker.py
