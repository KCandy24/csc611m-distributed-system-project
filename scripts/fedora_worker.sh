#chmod +x fedora_worker.sh
conda activate tesseract-env
python3 worker.py --config src/fedora_worker.txt
