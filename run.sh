#!/bin/bash
python3 compile_verifier.py
python3 check_format.py answers.json claims.json
