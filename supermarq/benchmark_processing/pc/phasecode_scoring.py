import json
import os
import csv
import supermarq
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configuration
input_directory = "ibmk/phasecode_ibmk" 
output_csv = "benchmark_resultsk/phasecode_benchmark_results.csv"

# Updated CSV Column Headers
headers = ["benchmark", "n_qubits", "n_rounds", "bit_state", "backend", "shots", "score", "job_id", "timestamp"]

all_rows = []

if not os.path.exists(input_directory):
    print(f"Error: Folder '{input_directory}' not found.")
else:
    for filename in os.listdir(input_directory):
        if filename.endswith(".json"):
            file_path = os.path.join(input_directory, filename)
            
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                nq = data["n_qubits"]
                nr = data["n_rounds"]
                bit_state = data["bit_state"]
                counts = data["counts"]
                
                pc_benchmark = supermarq.phase_code.PhaseCode(nq, nr, bit_state)
                corrected_counts = {bitstr[::-1]: count for bitstr, count in counts.items()}
                run_score = pc_benchmark.score(corrected_counts)
                
                row = {
                    "benchmark": data.get("benchmark", "PhaseCode"),
                    "n_qubits": nq,
                    "n_rounds": nr,
                    "bit_state": str(bit_state), 
                    "backend": data.get("backend"),
                    "shots": data.get("shots"),
                    "score": run_score,
                    "job_id": data.get("job_id"),
                    "timestamp": data.get("timestamp")
                }
                all_rows.append(row)
                print(f"Processed {filename}: Score = {run_score:.4f}")
                
            except Exception as e:
                print(f"Failed to process {filename}: {e}")

# Save to CSV
with open(output_csv, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=headers)
    writer.writeheader()
    writer.writerows(all_rows)