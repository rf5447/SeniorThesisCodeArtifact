import json
import os
import csv
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import supermarq

# Configuration
input_directory = "ibm2/vanilla_ibm" 
output_csv = "benchmark_results2/vanilla_qaoa_benchmark_results.csv"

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
    # Iterate through all JSON files in the directory
    for filename in os.listdir(input_directory):
        if filename.endswith(".json"):
            file_path = os.path.join(input_directory, filename)
            
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                # 1. Extract parameters
                n_qubits = data["n_qubits"]
                counts = data["counts"]
                
                # 2. Initialize the Vanilla QAOA benchmark
                qaoa_benchmark = supermarq.qaoa_vanilla_proxy.QAOAVanillaProxy(n_qubits)
                
                # Reverse each bitstring to convert Little-Endian (IBM) to Big-Endian (SupermarQ)
                # +1 is without this line, -1 is with
                corrected_counts = {bitstr[::-1]: count for bitstr, count in counts.items()}

                # 3. Calculate score
                run_score = qaoa_benchmark.score(corrected_counts)
                
                # 4. Prepare the row for CSV
                row = {
                    "benchmark": "QAOA_Vanilla",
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

# Write the aggregated data to a single CSV
with open(output_csv, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=headers)
    writer.writeheader()
    writer.writerows(all_rows)