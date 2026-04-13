from supermarq import converters
import supermarq
import cirq
from qiskit import qasm2, qasm3, transpile
import json
from datetime import datetime
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
import os

service = QiskitRuntimeService()
backend_names = ["ibm_fez", "ibm_marrakesh", "ibm_kingston"]
SHOTS = 2000

# Ensure the output directory exists
os.makedirs("ghz_ibm", exist_ok=True)

# 1. Organize circuits by backend
# Structure: { "backend_name": [list_of_transpiled_circs], ... }
backend_batches = {name: [] for name in backend_names}
# To keep track of n and method for the filenames later
metadata_batches = {name: [] for name in backend_names}

for n in [3, 4, 5, 7, 11, 25, 50, 75, 100, 125]:
    for method in ["ladder", "star", "logdepth"]:
        circ = supermarq.ghz.GHZ(n, method).circuit()
        
        try:
            circ_qiskit = converters.cirq_to_qiskit(circ)
            
            for backend_name in backend_names:
                print(f"Transpiling n={n}, method={method} for {backend_name}")
                backend = service.backend(backend_name)
                
                # Transpile specifically for THIS backend
                circ_t = transpile(circ_qiskit, backend)
                
                backend_batches[backend_name].append(circ_t)
                metadata_batches[backend_name].append({"n": n, "method": method, "backend_obj": backend})
                
        except Exception as e:
            print(f"Error preparing n={n}, method={method}: {e}")

# 2. Submit one job per backend
for backend_name in backend_names:
    circs = backend_batches[backend_name]
    metas = metadata_batches[backend_name]
    
    if not circs:
        continue

    print(f"\nSubmitting batch to {backend_name} ({len(circs)} circuits)")
    
    # Initialize Sampler for this specific machine
    sampler = SamplerV2(mode=metas[0]["backend_obj"])
    job = sampler.run(circs, shots=SHOTS)
    print(f"Job submitted! ID: {job.job_id()}")

    # Wait for result
    result = job.result()

    # 3. Save each circuit's data from the batch
    for i, pub_result in enumerate(result):
        m = metas[i]
        counts = pub_result.join_data().get_counts()

        output = {
            "benchmark": "GHZ",
            "n_qubits": m["n"],
            "method": m["method"],
            "backend": backend_name,
            "shots": SHOTS,
            "job_id": job.job_id(),
            "timestamp": str(datetime.now()),
            "counts": counts
        }

        filename = f"ghz_ibm/ghz_{m['n']}_{m['method']}_{backend_name}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2)
        
        print(f"Saved: {filename}")