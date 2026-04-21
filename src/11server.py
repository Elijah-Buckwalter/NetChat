# Author: Peyton Robinson

import sys
from socket import *
import threading as t
import time

# text colors
class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# ================================
# ###           init           ###
# ================================

# check the system arguments
if (len(sys.argv) < 2):
  print(bcolors.BOLD + "Usage: python3 11server.py <0 or 1>")
  print(" 0 = Simulation mode")
  print(" 1 = Over the Air mode" + bcolors.ENDC)
  sys.exit(1)
assert(len(sys.argv) == 2)

# set up variables
base_mode = int(sys.argv[1])   # simulation or OTA
port = 55555             # port
user_info = []                 # socket, address, username

# set up the IP
server_socket = socket(AF_INET, SOCK_STREAM)
server_socket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1) # allows reusing the IP address
if (base_mode == 0):                          # Simulation mode
  server_socket.bind(("127.0.0.1", port))

elif base_mode == 1:                          # Over the air mode
  # get IP from user
  invalid_ip = True
  while invalid_ip:
    try:
      IP = input("Enter server IP: ")
      server_socket.bind((IP, port))
      invalid_ip = False
    except socket.error:
      print(bcolors.FAIL + "Invalid IP." + bcolors.ENDC)
    except socket.timeout:
      print(bcolors.WARNING + "Connection timed out." + bcolors.ENDC)

# setup client client_threads
# accept_connections thread is started later in the code
client_threads = []





# ===============================
# ### handle client messaging ###
# ===============================
def client_handler(current_user, username):
  previous_target = 'NULL'   # used for quick messaging
  while True:
    # get message from client
    message = current_user.recv(200).decode()
    if len(message) == 0:
      # user forcefully left, remove user
      for index, info in enumerate(user_info):
        if info[0] == current_user:
          print(bcolors.OKCYAN + "@Server: \"" + user_info[index][2] + "\" forcefully left the server." + bcolors.WARNING)
          del user_info[index]
          break
      return

    # get command
    split_message = message.split();
    if len(split_message) == 0:
      continue

    command = split_message[0].strip()

    # handle commands
    if message == "help":                           # help command
      new_message = bcolors.WARNING + "@Server: Commands:\n"
      new_message += "help     - displays commands\n"
      new_message += "list     - displays users\n"
      new_message += "exit     - leave server\n"
      new_message += "p        - message previous user" + bcolors.ENDC
      current_user.send(new_message.encode())

    elif message == "list":                         # list command
      new_message = bcolors.WARNING + "@Server: list of users\n"
      for user in user_info:
        new_message += user[2]
        if user[0] == current_user:
          new_message += "<- you"
        new_message += "\n"
      new_message += bcolors.ENDC
      current_user.send(new_message.encode())

    elif message == "exit":                         # exit command
      for index, info in enumerate(user_info):
        if info[0] == current_user:
          print(bcolors.OKCYAN + "@Server: \"" + user_info[index][2] + "\" left the server." + bcolors.ENDC)
          del user_info[index]
          break
      return

    elif message[0] == 'p':                         # p command
      if previous_target != 'NULL':
        new_message = ' '.join(split_message[1:])
        new_message = bcolors.OKBLUE + username + ": " + new_message

        previous_target.send(new_message.encode())
      else:
        error_message = bcolors.WARNING + "@Server: You have no previous recievers." + bcolors.ENDC
        current_user.send(error_message.encode())


    # @ command
    elif message[0] == '@':                         # @ command
      reciever_user = split_message[0]
      reciever_user = reciever_user[1:] # remove @

      # check if user exists, and set target info
      user_exists = False
      target_socket = ''
      for info in user_info:
        if reciever_user == info[2]:
          # update target info
          target_socket = info[0]
          previous_target = info[0]
          user_exists = True
          break

      if user_exists:
        new_message = ' '.join(split_message[1:])
        new_message = bcolors.OKBLUE + username + ": " + new_message

        target_socket.send(new_message.encode())

      else:
        error_message = bcolors.WARNING + "@Server: User was not found. Type 'help' for more commands." + bcolors.ENDC
        current_user.send(error_message.encode())

    else:
      error_message = bcolors.FAIL + "@Server: Unrecognized command. Use \"@username\". Type 'help' for more commands." + bcolors.ENDC
      current_user.send(error_message.encode())





# ================================
# ### Accept connection thread ###
# ================================
server_socket.listen(1)
def accept_connections(number_threads):
  while True:
    # wait for incomming connections
    (sender_socket, sender_addr) = server_socket.accept()

    # request username
    invalid_username = True
    while invalid_username:
      username = sender_socket.recv(200).decode()

      if len(username) == 0:
        print(bcolors.WARNING + "@Server: Recieved empty user. Disconnecting from client." + bcolors.WARNING)
        break

      # check if user exists, and set target info
      user_exists = False
      for info in user_info:
        if username == info[2]:
          user_exists = True
          break

      if user_exists:
        error_message = "@Server: Error - User already exists."
        sender_socket.send(error_message.encode())
        continue
      else:
        invalid_username = False

    # store user's info and user's name
    user_info.append([sender_socket, sender_addr, username])

    print(bcolors.OKGREEN + "@Server: Connection started with \"" + username + "\"" + bcolors.ENDC)
    success_message = "@Server: Success"
    sender_socket.send(success_message.encode())

    # start new thread for client
    client_thread = t.Thread(target=client_handler, args=(sender_socket,username))
    client_threads.append(client_thread)
    client_threads[number_threads].start()
    number_threads += 1




# ==================================
# ###           threads          ###
# ==================================

# close threads
try:
  # start threads
  number_threads = 0
  connection_thread = t.Thread(target=accept_connections, args=(number_threads,))
  connection_thread.start()

  # close threads
  connection_thread.join()
  for t in client_threads:
    t.join()
except KeyboardInterrupt:
  print("@Server: Server manually closed.")
finally:
  server_socket.close()
  sys.exit(0)
