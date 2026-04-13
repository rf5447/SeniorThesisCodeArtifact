import json
import os
import csv
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import supermarq

# Configuration
input_directory = "ibmk/fswap_ibmk" 
output_csv = "benchmark_resultsk/fswap_qaoa_benchmark_results.csv"

# CSV Column Headers
headers = [
    "benchmark", 
    "n_qubits", 
    "backend", 
    "shots", 
    "score", 
    "job_id", 
    "timestamp"
]

all_rows = []

# Ensure directory exists
if not os.path.exists(input_directory):
    print(f"Error: Folder '{input_directory}' not found.")
else:
    for filename in os.listdir(input_directory):
        if filename.endswith(".json"):
            file_path = os.path.join(input_directory, filename)
            
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                # 1. Extract parameters
                n_qubits = data["n_qubits"]
                counts = data["counts"]
                
                # 2. Initialize the Fermionic Swap QAOA benchmark
                qaoa_benchmark = supermarq.qaoa_fermionic_swap_proxy.QAOAFermionicSwapProxy(n_qubits)
                
                # 3. Calculate score
                # The FSWAP proxy requires bitstring reversal to account for the SWAP network 
                # mapping vs the standard measurement order.
                
                # +1 is without this line, -1 is with
                corrected_counts = {bitstr[::-1]: count for bitstr, count in counts.items()}
                run_score = qaoa_benchmark.score(corrected_counts)
                
                # 4. Prepare the row for CSV
                row = {
                    "benchmark": "QAOA_FSWAP",
                    "n_qubits": n_qubits,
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

# Write results
df = pd.DataFrame(all_rows)
df.to_csv(output_csv, index=False)