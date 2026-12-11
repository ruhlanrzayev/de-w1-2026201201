# de-w1-<ID>

## Isletme sirasi
```
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate (Linux/Mac)
pip install -r requirements.txt
cd data
python ../src/gen_w1.py <ID>
cd ..
python src/step3_generator.py <ID>
python src/step4_formats.py <ID>
python src/step5_methods.py <ID>
python src/check_types.py <ID>
python src/make_report.py <ID>
```
Neticeler `results/` qovlugunda, hesabat `REPORT.md`-dedir.
