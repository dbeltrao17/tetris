#!/usr/bin/env python3
import os
import sys
import subprocess

def main():
    diretorio_base = os.path.dirname(os.path.abspath(__file__))
    venv_python = os.path.join(diretorio_base, "venv", "bin", "python")

    # Se estiver a correr no Python do sistema mas existir o venv, usa o venv
    if os.path.exists(venv_python) and sys.executable != venv_python:
        sys.exit(subprocess.call([venv_python, os.path.join(diretorio_base, "main.py")]))
    else:
        import main
        main.main()

if __name__ == "__main__":
    main()
