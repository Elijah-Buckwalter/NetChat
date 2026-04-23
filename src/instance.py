#!/usr/bin/env python3

# Author: Peyton Robinson

import subprocess
import time
import sys

# Lists the programs to choose to the user.
def print_menu():
    print("Usage: python menu.py <option>")
    print("              === menu ===")
    print("Option | Program   | Mode         | User type")
    print("+-------------------------------------------+")
    print("000    | 1-1       | Simulation   | Client")
    print("001    | 1-1       | Simulation   | Server")
    print("010    | 1-1       | Over the Air | Client")
    print("011    | 1-1       | Over the Air | Server")
    print("100    | Broadcast | Simulation   | Client")
    print("101    | Broadcast | Simulation   | Server")
    print("110    | Broadcast | Over the Air | Client")
    print("111    | Broadcast | Over the Air | Server")
    print("210    | Encrypted | Simulation   | Client")
    print("211    | Encrypted | Simulation   | Server")
    print("e      | exit")
    print("")


# Directs the user to the corresponding subprogram
def parse_command():
    program = ''
    transfer_mode = 0

    try:
        command = sys.argv[1]

        if command[0] == 'e':
            return '', 0

        base_mode = int(command[0])
        transfer_mode = int(command[1])
        user_type = int(command[2])

        programs = [['11client.py', '11server.py'], ['broad_cast_client.py', 'broad_cast_server.py'], ['encrypted_Sim_client.py', 'encrypted_Sim_server.py']]

        program = programs[base_mode][user_type]
    except Exception as e:
        print_menu()
        sys.exit(1)

    return program, str(transfer_mode)


# where the user enters from the terminal
if __name__ == '__main__':

    # variables used for calling the sub-program
    program = '11client.py'
    mode = '0'

    program, mode = parse_command()

    running_mode = ['Simulation', 'Over the Air']
    print(f"Running {program} in mode {running_mode[int(mode)]}.")
    try:
        subprocess.run(['python3', program, mode])
    except KeyboardInterrupt:
        print(f"{program} closed.")
    except Exception as e:
        print(e)
    # end
