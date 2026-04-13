import json
import os
import csv
import supermarq
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configuration
input_directory = "ibmk/hamsim_ibmk" 
output_csv = "benchmark_resultsk/hamsim_benchmark_results.csv"

# Updated CSV Column Headers for Hamiltonian Simulation
headers = ["benchmark", "n_qubits", "ts", "tt", "backend", "shots", "score", "job_id", "timestamp"]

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
                
                # Hamiltonian Simulation Features
                nq = data["n_qubits"]
                ts = data["ts"]
                tt = data["tt"]
                counts = data["counts"]
                
                # Instantiate Hamiltonian Simulation benchmark
                pc_benchmark = supermarq.hamiltonian_simulation.HamiltonianSimulation(nq, ts, tt)
                
                # Most IBM backends require bitstring reversal (endianness) for Supermarq
                corrected_counts = {bitstr[::-1]: count for bitstr, count in counts.items()}
                run_score = pc_benchmark.score(corrected_counts)
                
                row = {
                    "benchmark": data.get("benchmark", "HamiltonianSimulation"),
                    "n_qubits": nq,
                    "ts": ts,
                    "tt": tt, 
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