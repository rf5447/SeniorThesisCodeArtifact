#!/bin/bash
#SBATCH --job-name=ghz_gpu_timing
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=32G
#SBATCH --gres=gpu:1
#SBATCH --constraint=gpu80
#SBATCH --time=00:15:00
#SBATCH --mail-type=FAIL
#SBATCH --mail-user=rf5447@princeton.edu
#SBATCH --output=ghzgputiming_%j.out
#SBATCH --error=ghzgputiming_%j.out

module purge
module load anaconda3/2024.10
module load nvhpc/25.5
module load cudatoolkit/12.6
module load openmpi/nvhpc-25.5/4.1.8

conda activate cudaq-env

export OMPI_MCA_opal_cuda_support=true
export OMPI_MCA_btl='^openib'

echo "Running on node(s): $SLURM_JOB_NODELIST"
echo "CUDA_VISIBLE_DEVICES: $CUDA_VISIBLE_DEVICES"
hostname
nvidia-smi

/usr/bin/time -v srun python3 ghzgputiming.py