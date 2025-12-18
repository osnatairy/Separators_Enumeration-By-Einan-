import os
import json
import matplotlib.pyplot as plt
import numpy as np
import platform
import paramiko
import shutil

# First we need to know what machine we are running on
machine_name = platform.node()


def get_file_from_remote(hostname, port, username, password, remote_path, local_path):
    # Create an SSH client
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        # Connect to the remote server
        if username == "":
            username = input("Enter username: ")
            password = input("Enter password: ")
        ssh.connect("dragon-srv1.dds.technion.ac.il", port=port, username=username, password=password)
        sftp = ssh.open_sftp()
        files = sftp.listdir_attr(remote_path)
        files.sort(key=lambda x: x.st_mtime)
        files = [file.filename for file in files]
        for file in files:
            print("retrieving", file)
            sftp.get(remote_path + file, local_path + "\\" + file)
        sftp.close()
        print(f"File {remote_path} downloaded to {local_path}")
    except Exception as e:
        print(f"Failed to download file: {e}")
    finally:
        ssh.close()

def delete_directory(directory):
    if os.path.exists(directory):
        try:
            shutil.rmtree(directory)
            print(f"Directory {directory} and all its contents have been deleted.")
        except Exception as e:
            print(f"Failed to delete {directory}. Reason: {e}")
    else:
        print(f"Directory {directory} does not exist.")

def create_directory(directory):
    if not os.path.exists(directory):
        try:
            os.makedirs(directory)
            print(f"Directory {directory} created successfully.")
        except Exception as e:
            print(f"Failed to create directory {directory}. Reason: {e}")
    else:
        print(f"Directory {directory} already exists.")


def get_number_of_results(source = 'REMOTE', local_results_path = ""):
    if source == 'LOCAL':
        path = local_results_path
        if not os.path.exists(path):
            print(f"WARNING: Results directory {local_results_path} does not exist")
            return 0
        files = os.listdir(path)
        # count only files that start with 'run'. Make sure not to count directories
        # that start with 'run' and contain at least 2 files
        count = 0
        for f in files:
            if os.path.isdir(os.path.join(path, f)):
                if f.startswith('run'):
                    count += 1

        return count
    elif source == 'REMOTE':
        if machine_name == 'DESKTOP-P4DB9IQ':
            print(f"Running on {machine_name}")
            path = 'results'
        else:
            print("This script should run from DESKTOP-3Q9K1J8")
            exit(1)
        # Get result files from the remote machine
        # Use SFTP to get the file
        hostname = "dragon-srv1.dds.technion.ac.il"
        local_path = "C:\\Users\\einan\\PycharmProjects\\thesis\\Separators_Enumeration\\results\\temp\\"
        remote_path = "/data/home/einanregev/Separators_Enumaration/source/Separators_Enumeration/"
        print(f"Getting files from {remote_path + path} from {hostname}")
        delete_directory(local_path)
        create_directory(local_path)
        get_file_from_remote(hostname, 22, "einanregev", "ydfg265W!hk", remote_path + path + "/", local_path)

        path = local_path
        if not os.path.exists(path):
            print("Path does not exist")
            exit(-1)
    files = os.listdir(path)
    # count only files that start with 'run'. Make sure not to count directories
    # that start with 'run' and contain at least 2 files
    count = 0
    for f in files:
        if os.path.isdir(os.path.join(path, f)):
            if f.startswith('run'):
                count += 1
    return count


def get_run_files(run_number, source = 'REMOTE', local_results_path = "", res_number = 0):
    if source == 'LOCAL':
        #path = 'C:\\Users\\Einan\\Dropbox\\PC\\Documents\\Study\\Thesis\\Result_files\\results' + str(res_number) + '\\run' + str(run_number)
        path = local_results_path + "run" + str(run_number)
        if not os.path.exists(path):
            print(f"WARNING: Run number {run_number} does not exist")
            return None, None
        files = os.listdir(path)
        # We want the files sorted by the value of K for later analysis
        files.sort(key=lambda x: int(x.split('_')[2].split('.')[0]))
        return path, files
    elif source == 'REMOTE':
        if machine_name == 'DESKTOP-P4DB9IQ':
            print(f"Running on {machine_name}")
            path = 'results/run' + str(run_number)
            log_filename = path + '.log'
        else:
            print("This script should run from DESKTOP-3Q9K1J8")
            exit(1)
        # Get result files from the remote machine
        # Use SFTP to get the file
        hostname = "dragon-srv1.dds.technion.ac.il"
        #local_path = "C:\\Users\\einan\\PycharmProjects\\thesis\\Separators_Enumeration\\results\\temp\\"
        local_path = "C:\\Users\\einan\\PycharmProjects\\thesis\\Separators_Enumeration\\results\\"
        remote_path = "/data/home/einanregev/Separators_Enumaration/source/Separators_Enumeration/"
        print(f"Getting files from {remote_path + log_filename} from {hostname}")
        delete_directory(local_path)
        create_directory(local_path)
        get_file_from_remote(hostname, 22, "einanregev", "ydfg265W!hk", remote_path + path + "/", local_path)

        path = local_path
        if not os.path.exists(path):
            print("Path does not exist")
            exit(-1)
    files = os.listdir(path)
    # We want the files sorted by the value of K for later analysis
    files.sort(key=lambda x: int(x.split('_')[2].split('.')[0]))
    return path, files


def process_run_results_td(path, files, timedomain_K = 0):
    k_min = 0
    filename = files[0]
    # First get the data of the Takata results from the first run
    with open(os.path.join(path, filename), 'r') as f1:
        try: # The file may be incomplete due to the run being interrupted by timeout
            x = json.load(f1)
        except:
            print("Error loading Json file: ", filename)
            return None, None, None, None, None, None, None
        seperators2_len = x[3]
        print("seperators2: ", len(seperators2_len))
        t2 = np.array(x[5])  # times when separators found by Takata
        seperators2_len = np.array(seperators2_len)
        t2k = t2[seperators2_len <= timedomain_K]  # times when separators smaller than K found by Takata

    for filename in files:
        with open(os.path.join(path, filename), 'r') as f1:
            x = json.load(f1)
        #seperators1_len = x[2]
        K = x[6]

        # if K == k_min:
        #     print("K is k_min")

        t1 = np.array(x[4])  # times where separators were found by our algorithm

        if K == timedomain_K:
            return list(t1), list(t2k), seperators2_len
        else:
            continue

    #min_invalid_K = min(min_invalid_K, K)
    print(f"Time domain K not found: {timedomain_K}")
    return [], list(t2k), seperators2_len


def process_run_results(path, files):
    k_min = 0
    filename = files[0]
    # First get the data of the Takata results from the first run
    with open(os.path.join(path, filename), 'r') as f1:
        try: # The file may be incomplete due to the run being interrupted by timeout
            x = json.load(f1)
        except:
            print("Error loading Json file: ", filename)
            return None, None, None, None, None, None, None
        seperators2_len = x[3]
        print("seperators2: ", len(seperators2_len))
        t2 = np.array(x[5])  # times when separators found by Takata
        seperators2_len = np.array(seperators2_len)
        k_min = int(np.min(seperators2_len))  # minimum separator length
        print("Minimum separator size: ", k_min)
        t2_to_complete = x[9]  # time to complete Takata

    i = 0
    k_vect = []
    t1_vect = []
    t2k_vect = []
    t1_max_tdiff_vect = []
    t2k_max_tdiff_vect = []
    min_invalid_K = 1000000  # Just a big number to start going down from
    for filename in files:
        with open(os.path.join(path, filename), 'r') as f1:
            x = json.load(f1)
        #seperators1_len = x[2]
        K = x[6]

        # if K == k_min:
        #     print("K is k_min")

        t1 = np.array(x[4])  # times where separators were found by our algorithm
        # Note that seperators2_len, which contains the lengths of all separators found by Takata, contains separators of size greater than the maximum K
        # in the run. This happens because in each run we first run Takata and find all separators of all sizes, and then we run our algorithm with a specific K
        # starting from 1 and incrementing by one every run, but only until the run time of our algorithm reached the run time of the Takata algorithm.
        # This is to save run time - we are not much interested in large Ks where Takata is definitely faster than our algorithm. We know that as K increases,
        # the advantage of Takata over our algorithm becomes greater, so the stopping point is the K where the time to find all separators not greater than it,
        # is smaller for Takata.
        t2k = t2[seperators2_len <= K]  # times when separators smaller than K found by Takata


        if len(t1) < len(t2k):  # if we found fewer separators than Takata we are not interested in the results
            print(f"No improvement over Takata- did not find all separators of size up to K = {K}")
            min_invalid_K = min(min_invalid_K, K) # update the minimum invalid K to
            break
        else:
            k_vect.append(K)
            if len(t1) > 0:
                t1_vect.append(t1[-1])  # time of last separator found by our algorithm
                # maximum time difference between separators found by our algorithm - add 0 to the beginning to get the first separator
                t1_max_tdiff = np.max(
                    np.diff(np.insert(t1, 0, 0)))  # maximum time difference between separators found by our algorithm
            else:
                t1_vect.append(x[8])  # if no separators found then time is time to complete
                t1_max_tdiff = x[8]  # if no separators found then time to wait for a new result is time to complete
            if len(t2k) > 0:
                t2k_vect.append(t2k[-1])  # time of last separator found by Takata
                t2k_tdiff = np.diff(np.insert(t2k, 0, 0))
                t2k_max_tdiff = np.max(t2k_tdiff)  # maximum time difference between separators found by Takata
            else:
                t2k_vect.append(t2_to_complete)  # if no separators found then time is time to complete
                t2k_max_tdiff = t2_to_complete  # if no separators found then time to wait for a new result is time to complete

            t1_max_tdiff_vect.append(t1_max_tdiff)
            t2k_max_tdiff_vect.append(t2k_max_tdiff)

        i += 1
    #min_invalid_K = min(min_invalid_K, K)
    print(f"Maximum K to consider: {min_invalid_K - 1}")
    return np.array(k_vect).astype(int), np.array(t1_vect), np.array(t2k_vect), np.array(t1_max_tdiff_vect), np.array(t2k_max_tdiff_vect), seperators2_len, k_min, (min_invalid_K-1)


if __name__ == '__main__':


    #run_dirname = 'run_results_n_30_0.9'
    #local_results_path_conf = 'C:\\Users\\Einan\\PycharmProjects\\thesis\Separators_Enumeration' + '\\results\\' + run_dirname + '\\'

    config_file = 'show_results_conf.json'

    with open(config_file, 'r') as f:
        show_results_conf = json.load(f)

    show_results_conf = show_results_conf["config"]

    local_results_path_conf = show_results_conf['LOCAL_RESULTS_PATH'] + show_results_conf['RES_DIRNAME'] + '\\'

    k_dict = {}
    t1_dict = {}
    t2k_dict = {}
    t1_max_tdiff_dict = {}
    t2k_max_tdiff_dict = {}
    seperators2_len_list = []
    k_min_dict = {}
    plot_last = False
    timedomain = 0  # 0 for K domain, 1 for time domain
    timedomain_K = [9, 11, 13]  # K values to plot in time domain

    timedomain_K = [str(int(k)) for k in timedomain_K]  # Convert to integers
    # 2, 3, 4, 20, 25, 36
    result_number = 4 # Not used.

    if timedomain == 0:
        timedomain_K = [0]  # If we are in K domain, we don't need to iterate over K values for time domain

    cvect = ['r', 'b', 'g', 'm', 'c', 'y', 'k', '#FFA500', '#8A2BE2', '#00CED1']

    for K1 in timedomain_K:
        num_of_res = get_number_of_results(source='LOCAL', local_results_path=local_results_path_conf)
        max_cosidered_K_total = 1000000  # Just a big number to start going down from
        num_of_res_valid = 0
        for run_number in range(1, num_of_res+1):
            print("Processing run number: ", run_number)
            # Get the files from the remote server
            # path, files = get_run_files(run_number, source='REMOTE') # SEt to REMOTE to get the files from the remote server

            path, files = get_run_files(run_number, source='LOCAL', local_results_path = local_results_path_conf, res_number = result_number) # Set to LOCAL to get the files from the local machine
            if path is None:
                print(f"WARNING: Run number path in {run_number} is None")
                continue
            if len(files) <= 1:
                print(f"WARNING: Run number {run_number} has less than 2 files")
                continue
            else:
                num_of_res_valid += 1
            # Process the results
            if timedomain == 0:
                k_vect, t1_vect, t2k_vect, t1_max_tdiff_vect, t2k_max_tdiff_vect, seperators2_len, k_min, max_cosidered_K = process_run_results(path, files)

                max_cosidered_K_total = min(max_cosidered_K_total, max_cosidered_K)
                if k_vect is None:
                    print("Skipping run number ", run_number)
                    continue
                # Add the results to the dictionaries
                for i in range(len(k_vect)):
                    k = int(k_vect[i])
                    if not k in t1_dict:
                        t1_dict[k] = [t1_vect[i]]
                        t2k_dict[k] = [t2k_vect[i]]
                        t1_max_tdiff_dict[k] = [t1_max_tdiff_vect[i]]
                        t2k_max_tdiff_dict[k] = [t2k_max_tdiff_vect[i]]
                        k_min_dict[k] = [k_min]
                    else:
                        t1_dict[k].append(t1_vect[i])
                        t2k_dict[k].append(t2k_vect[i])
                        t1_max_tdiff_dict[k].append(t1_max_tdiff_vect[i])
                        t2k_max_tdiff_dict[k].append(t2k_max_tdiff_vect[i])
                        k_min_dict[k].append(k_min)
                seperators2_len_list = seperators2_len_list + seperators2_len.tolist()


            else:
                t1_timedomain, t2_timedomain, seperators2_len = process_run_results_td(path, files, timedomain_K = int(K1))       # Add the results to the dictionaries
                k = int(K1)
                if len(t1_timedomain) != len(t2_timedomain):
                    print(f"Error: Number of separators found by our algorithm does not match the number of separators found by Takata for K={k}. {len(t1_timedomain)} != {len(t2_timedomain)}")
                if t1_timedomain == []:
                    print("Skipping run number ", run_number)
                    continue
                if not k in t1_dict:
                    t1_dict[k] = [t1_timedomain]
                    t2k_dict[k] = [t2_timedomain]
                else:
                    t1_dict[k].append(t1_timedomain)
                    t2k_dict[k].append(t2_timedomain)
                #seperators2_len_list = seperators2_len_list + seperators2_len.tolist()
                num_K1 = np.sum(seperators2_len <= k)
                if num_K1 != len(t2_timedomain):
                    print(f"Error: Number of separators found by Takata for K={k} does not match the number of separators of size <= K. {num_K1} != {len(t2_timedomain)}")
                    exit(-1)

        # Save the results to a file
        if timedomain == 0:
            data_to_dump = {
                    "t1_dict": t1_dict,
                    "t2k_dict": t2k_dict,
                    "t1_max_tdiff_dict": t1_max_tdiff_dict,
                    "t2k_max_tdiff_dict": t2k_max_tdiff_dict,
                    "seperators2_len_list": seperators2_len_list,
                    "k_min_dict": k_min_dict,
                    "max_cosidered_K": max_cosidered_K_total
                }
        else:
            data_to_dump = {
                "t1_vect": t1_dict,
                "t2k_vect": t2k_dict
                #"seperators2_len_list": seperators2_len_list
            }


        #output_file = 'results/show_results/results.json'
        #with open(output_file, 'w') as f1:
        #    json.dump(data_to_dump, f1, indent=2)
        #print(f"Data dumped to {output_file}")
        #exit(0)

    if timedomain == 1:
        print("Plotting results in time domain")
        i = 1
        # Get the results from the dictionaries
        for K in timedomain_K:
            K1 = int(K)
            if K1 not in t1_dict:
                print(f"Error: No results for K = {K1}")
                exit(-1)
            if K1 not in t2k_dict:
                print(f"Error: No results for Takata for K = {K1}")
                exit(-1)
            t1 = t1_dict[K1]
            t2k = t2k_dict[K1]
            flat_list1 = [item for sublist in t1 for item in sublist]
            flat_list2 = [item for sublist in t2k for item in sublist]
            max_value1 = max(flat_list1)
            max_value2 = max(flat_list2)
            time_support = np.linspace(0, max(max_value1, max_value2), 100)
            y1, bin_edges = np.histogram(flat_list1, bins=time_support)
            y1_cum = np.cumsum(y1)
            y2, bin_edges = np.histogram(flat_list2, bins=time_support)
            y2_cum = np.cumsum(y2)
            plt.figure(1)
            plt.suptitle(show_results_conf['PLOT_TITLE'])
            plt.plot(bin_edges[:-1], y1_cum/num_of_res_valid, linestyle='-' , color = cvect[i], label=f'Our Algorithm K={K1}')
            plt.plot(bin_edges[:-1], y2_cum/num_of_res_valid, linestyle='--' , color = cvect[i], label=f'Takata K={K1}')
            i += 1
            plt.xlabel('Time [sec]')
            plt.ylabel('Mean number of minimal separators found up to time')
            plt.title(f'Minimal separators $\leq$ K found vs Time')
        plt.legend(loc='upper left', bbox_to_anchor=(1, 1))
        plt.tight_layout()
        plt.grid()
        plt.savefig('figures\\' + show_results_conf['RES_DIRNAME'] + "TD_FIG_1" + ".png", format='png', dpi=300)


    else:
        print("Plotting results in K domain")
        # Get the results from the dictionaries
        mean_t1_k = np.array([np.mean(t1_dict[k]) for k in t1_dict]) # mean time to find the last separator
        mean_t2k_k = np.array([np.mean(t2k_dict[k]) for k in t2k_dict]) # mean time to find the last separator by Takata
        max_t1_max_tdiff = np.array([np.mean(t1_max_tdiff_dict[k]) for k in t1_max_tdiff_dict]) # maximum time to wait between separators
        max_t2k_max_tdiff = np.array([np.mean(t2k_max_tdiff_dict[k]) for k in t2k_max_tdiff_dict]) # maximum time to wait between separators by Takata
        k_vect = np.array([k for k in t1_dict])
        k_min = np.min([np.min(k_min_dict[k]) for k in k_min_dict]) # minimum separator length
        k_max = int(np.max(seperators2_len_list))
        K_support_takata = np.where((np.array(k_vect) >= k_min) & (np.array(k_vect) <= k_max))  # K values that are valid for plotting
        K_support = np.where((np.array(k_vect) >= k_min) & (np.array(k_vect) <= max_cosidered_K_total))  # K values that are valid for plotting

        # Plot the results
        plt.figure(1)
        plt.suptitle(show_results_conf['PLOT_TITLE'])
        plt.plot(k_vect[K_support], mean_t1_k[K_support], marker = '.', color = 'r', label = 'Our Algorithm')
        plt.plot(k_vect[K_support_takata], mean_t2k_k[K_support_takata], marker = '.', color = 'b', label = 'Takata')
        plt.yscale('log')
        plt.xlabel('K')
        yaxis_min = np.min(np.concatenate((mean_t1_k[K_support], mean_t2k_k[K_support_takata])))
        yaxis_min = np.power(10, np.floor(np.log10(yaxis_min)))
        yaxis_max = np.max(np.concatenate((mean_t1_k[K_support], mean_t2k_k[K_support_takata])))
        yaxis_max = np.power(10, np.ceil(np.log10(yaxis_max)))
        plt.ylim(yaxis_min, yaxis_max)
        plt.ylabel('Delay [sec]')
        plt.title('Mean time to the last separator')
        plt.xticks(range(int(k_min), int(k_vect[K_support_takata[0][-1]]) + 1, 5))
        plt.grid()
        plt.legend()
        plt.savefig('figures\\' + show_results_conf['RES_DIRNAME'] + "FIG_1" + ".png", format='png', dpi=300)

        plt.figure(2)
        plt.suptitle(show_results_conf['PLOT_TITLE'])
        plt.plot(k_vect[K_support], max_t1_max_tdiff[K_support], marker='.', color='r', label='Our Algorithm')
        plt.plot(k_vect[K_support_takata], max_t2k_max_tdiff[K_support_takata], marker='.', color='b', label='Takata')
        plt.yscale('log')
        yaxis_min = np.min(np.concatenate((max_t1_max_tdiff[K_support], max_t2k_max_tdiff[K_support_takata])))
        yaxis_min = np.power(10, np.floor(np.log10(yaxis_min)))
        yaxis_max = np.max(np.concatenate((max_t1_max_tdiff[K_support], max_t2k_max_tdiff[K_support_takata])))
        yaxis_max = np.power(10, np.ceil(np.log10(yaxis_max)))
        plt.ylim(yaxis_min, yaxis_max)
        plt.xlabel('K')
        plt.ylabel('Delay [sec]')
        plt.title('Maximum delay between separators')
        plt.xticks(range(int(k_min), int(k_vect[K_support_takata[0][-1]]) + 1, 5))  # Set x-axis ticks to integers
        plt.grid()
        plt.legend()
        plt.savefig('figures\\' + show_results_conf['RES_DIRNAME'] + "FIG_2" + ".png", format='png', dpi=300)

        if len(seperators2_len_list) == 0:
            print("No separators found")
            exit(0)
        N = np.max(seperators2_len_list)
        y, bin_edges = np.histogram(seperators2_len_list, bins=(np.arange(k_min, N+2) - 0.5))
        y_cum = np.cumsum(y)

        plt.figure(3)
        plt.suptitle(show_results_conf['PLOT_TITLE'])
        plt.bar(bin_edges[:-1] + 0.5, y/num_of_res_valid, width=1, align='edge', edgecolor='black', alpha=0.7)
        plt.yscale('log')
        plt.xlim(0, N+1)
        plt.xticks(range(0, N + 2, 5))  # Set x-axis ticks to integers
        plt.xlabel('K')
        plt.ylabel('Mean number of separators with size K')
        plt.title('Histogram of separators size')
        plt.savefig('figures\\' + show_results_conf['RES_DIRNAME'] + "FIG_3" + ".png", format='png', dpi=300)

        plt.figure(4)
        plt.suptitle(show_results_conf['PLOT_TITLE'])
        plt.plot(bin_edges[:-1] + 0.5, y_cum/num_of_res_valid, marker = '.')
        plt.yscale('log')
        plt.grid()
        plt.xlim(0, N+1)
        plt.xticks(range(0, N + 2, 5))  # Set x-axis ticks to integers
        plt.xlabel('K')
        plt.ylabel('Mean number of separators with size $\leq$ K')
        plt.title('Cumulative Histogram of separators size')
        plt.savefig('figures\\' + show_results_conf['RES_DIRNAME'] + "FIG_4" + ".png", format='png', dpi=300)

    #plt.legend(legend_vect)
    plt.show()