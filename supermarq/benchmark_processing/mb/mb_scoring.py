import json
import os
import csv
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import supermarq

# --- 1. CONFIGURATION ---
input_directory = "ibmk/mb_ibmk"
output_csv = "benchmark_resultsk/mb_benchmark_results.csv"
headers = ["benchmark", "n_qubits", "backend", "shots", "score", "job_id", "timestamp"]

new_rows = []

# --- 2. DATA PROCESSING ---
print("Starting processing of all files in directory...")

for filename in os.listdir(input_directory):
    if not filename.endswith(".json"):
        continue

    file_path = os.path.join(input_directory, filename)

    if not os.path.isfile(file_path):
        continue

    try:
        print(f"Scoring {filename}... (This may take a few minutes for 20 qubits)")
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        counts = data["counts"]
        # IBM Little-Endian to SupermarQ Big-Endian
        corrected_counts = {bitstr[::-1]: count for bitstr, count in counts.items()}

        # Calculate SupermarQ score
        mb_benchmark = supermarq.mermin_bell.MerminBell(data["n_qubits"])
        run_score = mb_benchmark.score(corrected_counts)

        new_rows.append({
            "benchmark": data.get("benchmark", "MerminBell"),
            "n_qubits": data["n_qubits"],
            "backend": data.get("backend"),
            "shots": data.get("shots"),
            "score": run_score,
            "job_id": data.get("job_id"),
            "timestamp": data.get("timestamp")
        })
        print(f"Successfully scored {filename}: {run_score}")

    except Exception as e:
        print(f"Failed to process {filename}: {e}")

# --- 3. APPEND TO CSV ---
if new_rows:
    with open(output_csv, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writerows(new_rows)
    print(f"\nSuccess! Added {len(new_rows)} rows to {output_csv}")
else:
    print(f"\nNo new data was added. Check if files exist in {input_directory}/.")