import os

# Lists the programs to choose to the user.
def print_menu():
    print("=== menu ===")
    print("000 | 1-1       | Simulation   | Client")
    print("001 | 1-1       | Simulation   | Server")
    print("010 | 1-1       | Over the Air | Client")
    print("011 | 1-1       | Over the Air | Server")
    print("100 | Broadcast | Simulation   | Client")
    print("101 | Broadcast | Simulation   | Server")
    print("110 | Broadcast | Over the Air | Client")
    print("111 | Broadcast | Over the Air | Server")
    print("20  |           | Over the Air | Client")
    print("21  |           | Over the Air | Server")


    print("Command: ")

# Directs the user to the corresponding subprogram
def direct_user():
    # get user input
    print_menu()
    print("Command: ")

    # TODO convert user command into numbers ###
    base_mode = 0
    transfer_mode = 0
    user_type = 0

    if base_mode == 0:                   # 1-1
        if transfer_mode == 0:           # simulation
            if user == 0:                # client
                subprocess.run(['python3', '11client.py', '0'])
            elif user == 1:              # server
                subprocess.run(['python3', '11server.py', '0'])
        elif transfer_mode == 1:         # OTA
            if user == 0:                # client
                subprocess.run(['python3', '11client.py', '1'])
            elif user == 1:              # server
                subprocess.run(['python3', '11server.py', '1'])
        else:                           # Error
            print("Error: Not an option.")
            return True

    elif base_mode == 1:                 # broadcast
        if transfer_mode == 0:           # simulation
            if user == 0:                ## client
                subprocess.run(['python3', 'broad_cast_client.py', '0'])
            elif user == 1:              ## server
                subprocess.run(['python3', 'broad_cast_server.py', '0'])
        elif transfer_mode == 1:         # OTA
            if user == 0:                ## client
                subprocess.run(['python3', 'broad_cast_client.py', '1'])
            elif user == 1:              ## server
                subprocess.run(['python3', 'broad_cast_server.py', '1'])
        else:                           ### Error
            print("Error: Not an option.")
            return True

    elif base_mode == 2:
        # AI-based implementation: encrypted OTA 1-1 chatting
        if user == 0:                    ## Client
            subprocess.run(['python3', 'encrypted_OTA_chat.py', '0'])
        elif user == 1:                  ## Server
            subprocess.run(['python3', 'encrypted_OTA_chat.py', '1'])
        else:
            print("Error: Not an option.")
            return True

    else:                               ### Error
        print("Error: Not an option.")
        return True

    return False

# where the user enters from the terminal
if __name__ == '__main__':
    loop = True
    while loop:
        loop = direct_user()
