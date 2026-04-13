import collections
import time
import csv
import os
import socket
import subprocess

import cudaq
cudaq.set_target("nvidia")

from cudaqghz import GHZ_CUDAQ
from cudaqsimulation import noisy_cudaq_simulation, cudaq_simulation

def print_hardware_info():
    print("=" * 60)
    print("Hardware / job environment info")
    print("=" * 60)

    # Host / SLURM environment
    print(f"Hostname: {socket.gethostname()}")
    print(f"SLURM job ID: {os.environ.get('SLURM_JOB_ID', 'N/A')}")
    print(f"SLURM node list: {os.environ.get('SLURM_JOB_NODELIST', 'N/A')}")
    print(f"CUDA_VISIBLE_DEVICES: {os.environ.get('CUDA_VISIBLE_DEVICES', 'N/A')}")

    # CPU info
    try:
        cpu_model = subprocess.check_output(
            "lscpu | grep 'Model name' | sed 's/Model name:[[:space:]]*//'",
            shell=True,
            text=True,
        ).strip()
        print(f"CPU: {cpu_model}")
    except Exception as e:
        print(f"CPU: could not query ({e})")

    # GPU info
    try:
        gpu_info = subprocess.check_output(
            "nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader",
            shell=True,
            text=True,
        ).strip()
        if gpu_info:
            print("GPU(s):")
            for line in gpu_info.splitlines():
                print(f"  {line}")
        else:
            print("GPU: none detected")
    except Exception as e:
        print(f"GPU: could not query ({e})")

    # CUDA-Q backend/target
    try:
        tgt = cudaq.get_target()
        try:
            print(f"CUDA-Q target: {tgt.name}")
        except Exception:
            print(f"CUDA-Q target: {tgt}")
    except Exception as e:
        print(f"CUDA-Q target: could not query ({e})")

    print("Requested CUDA-Q backend: nvidia")
    print("=" * 60)


def run_one_case(method, num_qubits):
    print(f"\nmethod = {method}, num_qubits = {num_qubits}")

    t0 = time.perf_counter()
    ghz = GHZ_CUDAQ(num_qubits, method=method)
    ghz_kernel = ghz.kernel()
    t1 = time.perf_counter()
    build_ms = (t1 - t0) * 1e3

    error_prob = 0.0

    s0 = time.perf_counter()
    counts = noisy_cudaq_simulation(ghz_kernel, num_qubits, p=error_prob, shots=1000)
    s1 = time.perf_counter()
    sim_ms = (s1 - s0) * 1e3

    c0 = time.perf_counter()
    score = ghz.score(counts)
    c1 = time.perf_counter()
    score_ms = (c1 - c0) * 1e3

    total_ms = build_ms + sim_ms + score_ms

    print(
        f"  With {error_prob*100:.1f}% error probability, "
        f"GHZ score = {score:.4f} | sim time: {sim_ms:.2f} ms "
        f"| score time: {score_ms:.2f} ms"
    )

    return [
        method,
        num_qubits,
        f"{score:.6f}",
        f"{build_ms:.3f}",
        f"{sim_ms:.3f}",
        f"{score_ms:.3f}",
        f"{total_ms:.3f}",
    ]

print_hardware_info()

out_path = "ghz_timing_results_cudaq_includingwarmup_ordered.csv"
write_header = not os.path.exists(out_path)

with open(out_path, "a", newline="") as f:
    w = csv.writer(f)
    if write_header:
        w.writerow([
            "method",
            "num_qubits",
            "Score (0.0% error)",
            "Kernel creation time (ms)",
            "Simulation time (ms)",
            "Score calculation time (ms)",
            "Total time (ms)"
        ])

    # uncomment the following to discard the first run as a warm-up (not written to CSV)
    # _ = run_one_case("star", 3)

    # real runs: 3 repetitions for 3 through 10
    for rep in range(3):
        print("\n" + "=" * 60)
        print(f"Timed repetition {rep + 1}/3")
        print("=" * 60)

        for method in ["ladder", "logdepth", "star"]:
            for num_qubits in range(3, 11):
                row = run_one_case(method, num_qubits)
                w.writerow(row)
                f.flush()

print(f"\nWrote results to {out_path}")