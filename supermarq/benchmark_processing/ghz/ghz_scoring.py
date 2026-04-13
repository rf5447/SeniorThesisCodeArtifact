import json
import os
import csv
from supermarq import converters
import supermarq
import cirq
from qiskit import qasm2, qasm3, transpile

# Configuration
input_directory = "ibmk/ghz_ibmk" 
output_csv = "benchmark_resultsk/ghz_benchmark_results.csv"

# CSV Column Headers
headers = [
    "benchmark", 
    "n_qubits", 
    "method", 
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
                
                # 1. Extract parameters to initialize the GHZ object
                n_qubits = data["n_qubits"]
                method = data["method"]
                counts = data["counts"]
                
                # 2. Initialize the specific GHZ benchmark to use its .score() method
                # This ensures the 'ideal_dist' is correctly generated for this N
                ghz_benchmark = supermarq.ghz.GHZ(n_qubits, method)
                # Reverse each bitstring to convert Little-Endian (IBM) to Big-Endian (SupermarQ)
                corrected_counts = {bitstr[::-1]: count for bitstr, count in counts.items()}

                # 3. Calculate Hellinger Fidelity score
                run_score = ghz_benchmark.score(corrected_counts)
                
                # 4. Prepare the row for CSV
                row = {
                    "benchmark": data.get("benchmark", "GHZ"),
                    "n_qubits": n_qubits,
                    "method": method,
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