# de-w1-2026201201

## Isletme sirasi
```
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate (Linux/Mac)
pip install -r requirements.txt
cd data
python ../src/gen_w1.py 2026201201
cd ..
python src/step3_generator.py 2026201201
python src/step4_formats.py 2026201201
python src/step5_methods.py 2026201201
python src/check_types.py 2026201201
python src/make_report.py 2026201201
```
Neticeler `results/` qovlugunda, hesabat `REPORT.md`-dedir.
