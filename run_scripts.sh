#!/bin/bash

start_time=$(date +%s)

source ~/Separators_Enumaration/env/bin/activate

# Array of integers to pass as parameters
params=(51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94 95 96 97 98 99 100)

# Loop through the parameters and execute the Python script
# for param in "${params[@]}"; do
for param in {1..2000}; do
    echo "Running script with parameter: $param"
    python3 run_script.py "$param"
    
    # Capture the exit code of the Python script
    exit_code=$?
    echo "Exit code: $exit_code"
    echo "-------------------------"
done

end_time=$(date +%s)
# Calculate the elapsed time in seconds
elapsed_time=$((end_time - start_time))
echo "Run time: $elapsed_time seconds"
