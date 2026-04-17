import sys
import os
import random
import string
from socket import *

import threading
import time

# check the system arguments
if (len(sys.argv) < 3):
  print("Usage: python3 <11client.py> <Simulation_or_OTA>")
  sys.exit(1)
assert(len(sys.argv) == 3)

# init
base_mode = int(sys.argv[2])   # simulation or OTA
relay_port = 55555
user_info = []
user_names = []

server_socket = socket(AF_INET, SOCK_STREAM)
if (base_mode == 0):
  server_socket.connect(("127.0.0.1", relay_port))

elif base_mode == 1:
  # get IP from user
  invalid_ip = True
  while invalid_ip:
    try:
      IP = input("Enter server IP: ")
      server_socket.bind((IP, relay_port))
    except socket.error:
      print("Invalid IP.")
    except socket.timeout:
      print("Connection timed out.")

connection_thread = Thread(target=accept_connections)
client_threads = []

# Accept connection thread
server_socket.listen(1)
def accept_connections():
  i = 0
  while True:
    # wait for incomming connections
    (sender_socket, sender_addr) = server_socket.accept()
    # request username
    username = sender_socket.recv(200)
    # store user's info and user's name
    user_info.append([sender_socket, sender_addr])
    users.append(username)
    # start new thread for client
    client_thread = Thread(target=client_handler(), arg=(i,))
    client_threads[i].start()
    client_threads.append(client_thread)
    i += 1

# handle client messaging
def client_handler(task_id):
  current_user = user_info[i][0];

  while True:
    # get message from client
    message = current_user.recv(200)

    if message[0] == "@"
        # TODO extract username and text
        username = ""
        if username in user_names:
            current_user.send(message)
        else:
            error_message = "User was not found."
            current_user.send(error_message)
    else:
        error_message = "Use correct @ format."
        current_user.send(error_message)

# close clients
for t in client_threads:
  t.join()

# close
server_socket.close()
