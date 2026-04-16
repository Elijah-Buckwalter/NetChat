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
# TODO user dictionaries


server_socket = socket(AF_INET, SOCK_STREAM)
if (base_mode == 0):
  server_socket.connect(("127.0.0.1", relay_port))

elif base_mode == 1:
  # get IP from user
  invalid_ip = True
  while invalid_ip:
    try:
      IP = input("Enter server IP: ")
      server_socket.connect((IP), relay_port)
    except socket.error:
      print("Invalid IP.")
    except socket.timeout:
      print("Connection timed out.")

connection_thread = Thread(target=accept_connections)
client_threads = []

# Accept connection thread
def accept_connections():
    print("hoi")

    # wait for incomming connections
    # request username
    # add username to users dictionary
    # start new thread for client

# handle client messaging
def client_handler():
    print("helloi")

    # get message from client
    # if message starts with @
        # extract username and text
        # if username exists
            # send message to user
        # elif username does not exist
            # print(user was not found)
    # else
        # error_message = "Use correct @ format."
        # send error message to client

# close clients


# close
server_socket.close()
