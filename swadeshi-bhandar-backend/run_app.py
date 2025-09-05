from dotenv import load_dotenv
import os
import subprocess

load_dotenv()

subprocess.run(['venv/bin/python', 'main.py'], env=os.environ)
