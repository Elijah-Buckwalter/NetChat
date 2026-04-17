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

client_socket = socket(AF_INET, SOCK_STREAM)
if (base_mode == 0):
  client_socket.connect(("127.0.0.1", relay_port))

elif base_mode == 1:
  # get IP from user
  invalid_ip = True
  while invalid_ip:
    try:
      IP = input("Enter server IP: ")
      client_socket.connect((IP), relay_port)
    except socket.error:
      print("Invalid IP.")
    except socket.timeout:
      print("Connection timed out.")

# send username to server
username = input("Enter your username: ")
client_socket.send(username.decode())

# init threads
bg_thread = Thread(target=recieve_message)
main_thread = Thread(target=send_msg)

# BG thread
def recieve_message():
  data = sender_socket.recv(1024)
  if len(data) > 0:
    print("External Message: ", data.decode())

# Main thread
def send_message():
  message = input("Enter a message (use @ for the specific user): ")
  client_socket.send(message.encode())

# close
client_socket.close()
