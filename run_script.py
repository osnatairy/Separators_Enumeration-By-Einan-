import os
import json
import time
import math
import subprocess
import sys

if __name__ == '__main__':

    if len(sys.argv) != 2:
        print("Usage: python run_script.py <integer>")
        n = input("Press Enter to exit or a number parameter to continue...")
        try:
            run_number = int(n)
        except:
            sys.exit(1)
    else:
        try:
            # Parse the integer parameter
            run_number = int(sys.argv[1])
        except ValueError:
            print("Error: The argument must be an integer.")
            sys.exit(1)
    print("Run script stared with run number: ", run_number)
    run_start = time.time()
    path = 'results\\run_results\\run'+str(run_number)
    log_filename = path + '.log'

    if not os.path.exists(path):
        os.makedirs(path)
    print("Log will be printed to ", log_filename)

    # Path to the virtual environment's Python interpreter
    venv_python = os.path.join(os.getcwd(), 'venv', 'Scripts', 'python.exe')

    iteration = 0
    with open('config_test_SmallMinimalSeps.json', 'r') as f1:
        configuration = json.load(f1)
    max_k = configuration['NUM_NODES']
    # If we run the RankedEnumSeps, we only need to run it for K=1
    if configuration['ALGORITHM'] == 'RankedEnumSeps':
        configuration['SKIP3'] = 0 # don't skip SmallMinimalSeps
        configuration['SKIP1'] = 1 # skip RankedEnumSeps
    elif configuration['ALGORITHM'] == 'SmallMinimalSeps':
        configuration['SKIP3'] = 1
        configuration['SKIP1'] = 0 # don't skip RankedEnumSeps
    else:
        print("Unknown algorithm {configuration['ALGORITHM']} in config_test_SmallMinimalSeps.json")
        exit(-1)
    if configuration['SKIP3'] == 0:
        k_range = [1]
    else:
        k_range = list(range(1, max_k+1))

    with open(log_filename, 'a') as log_file:
        for K in k_range:
            with open('config_test_SmallMinimalSeps.json', 'r') as f1:
                configuration = json.load(f1)

            configuration['K'] = K
            filename = f'result_K_{K}.json'
            if iteration == 0:
                configuration['RUN_NUMBER'] = run_number # run number is fixed at configuration
                configuration['SKIP2'] = 0 # initially don't skip Takata
                configuration['RAND_ST'] = [] # initially randomize s ant t
                configuration['LIMIT_RUNTIME'] = configuration['FIRST_RUNTIME']
                max_time = configuration['FIRST_RUNTIME']
            else:
                configuration['SKIP2'] = 1 # skip Takata
                configuration['RAND_ST'] = list(st) # use the s and t from the first run
            if iteration == 1:
                configuration['LIMIT_RUNTIME'] = math.ceil(elapsed_time*4) # use the run time of the first run as limit
                max_time = elapsed_time*4

            full_path = os.path.join(path, filename)
            configuration['RESULT_FILENAME'] = full_path
            with open('config_test_SmallMinimalSeps.json', 'w') as f2:
                json.dump(configuration, f2, indent=2)
            start = time.time()
            print("Starting test_SmallMinimalSeps")
            #os.system(f'python test_SmallMinimalSeps.py > {log_filename} 2>>&1')
            try:
                result = subprocess.run([venv_python, "test_SmallMinimalSeps.py"], text=True, stdout=log_file,
                                        stderr=subprocess.STDOUT, check=True)
                #result = subprocess.run([venv_python, "test_SmallMinimalSeps.py"])

            except subprocess.CalledProcessError as e:
                print(f"Command failed with return code {e.returncode}")
                print(f"K: {K}")
                exit(-1)
            end = time.time()
            print("test_SmallMinimalSeps run completed")
            elapsed_time = end - start

            if iteration == 0:
                with open(full_path, 'r') as f3:
                    x = json.load(f3)
                st = x[7]
            print(f"K={K} took {elapsed_time / 3600:.4f} hours")
            if elapsed_time > max_time:
                print("Aborting")
                break
            iteration += 1
    print(f"Total run time: {(time.time() - run_start) / 3600} hours")
    print("Run completed")