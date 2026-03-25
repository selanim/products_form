python -m venv .venv
.venv\Scripts\activate


pip install -r requirements.txt


pip install openpyxl
pip install reportlab
uvicorn app.main:app --reload --port 5006

CREATE DATABASE selanim_pay;


pyinstaller --onefile --windowed main.py