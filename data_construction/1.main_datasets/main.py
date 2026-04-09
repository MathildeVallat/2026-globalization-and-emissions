#%%

import subprocess
from pathlib import Path

PROJECT_ROOT = Path("I:\Workdata/706651\Projects\TradeAndEmissions/replication_package\codes\data_construction/1.main_datasets/py")

def run_script(script_path):
    print(f"\nRunning {script_path}")
    try:
        result = subprocess.run(
            ["python", str(script_path)],
            check=True,
            capture_output=True,
            text=True
        )
        if result.stdout.strip():
            print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"\nError running {script_path}:\n{e.stderr}")
        exit(1)

EXECUTION_SEQUENCE = [
  "1.BACI.py",
  "2.Offshoring.py",
  "3.WES.py",
  "4.CIP",
  "5.Energi",
  "6.OutputProductShares.py",  
  "7.OutputProductSharesExports.py",
  "8.Exiobase",  
  "9.PRTR_EUETS.py",  
  "10.sample_manuems.py",  
  "11.samples_2.0.py",  
]

for item in EXECUTION_SEQUENCE:
    path = PROJECT_ROOT / item
    if path.is_file() and path.suffix == ".py":
        run_script(path)
    elif path.is_dir():
        scripts = sorted([f for f in path.glob("*.py") if f.is_file()])
        for script in scripts:
            run_script(script)
    else:
        print(f"\WARNING {item}: not found in project root, skipping")
print(f"\nAll scripts executed successfully.")
