# Worker run script for Alpine Linux
# chmod +x alpine_worker.sh

source ~/.venv/ocr-worker/bin/activate
OMP_THREAD_LIMIT=1 python worker.py
