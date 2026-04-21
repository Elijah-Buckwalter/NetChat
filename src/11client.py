# Author: Peyton Robinson

import sys
import os
import random
import string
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

# ============
# ### init ###
# ============

# check the system arguments
if (len(sys.argv) < 2):
  print(bcolors.BOLD + "Usage: python3 <11client.py> <Simulation_or_OTA>" + bcolors.ENDC)
  sys.exit(1)
assert(len(sys.argv) == 2)

# init variables
base_mode = int(sys.argv[1])   # simulation or OTA
port = 55555

client_socket = socket(AF_INET, SOCK_STREAM)
if (base_mode == 0):
  client_socket.connect(("127.0.0.1", port))

elif base_mode == 1:
  # get IP from user
  invalid_ip = True
  while invalid_ip:
    try:
      IP = input("Enter server IP: ")
      client_socket.settimeout(5.0)
      client_socket.connect((IP, port))
      client_socket.settimeout(None)
      invalid_ip = False
    except Exception as e:
      print(bcolors.FAIL + "Invalid IP." + bcolors.ENDC)

# send username to server
invalid_username = True
while invalid_username:
  username = input("Enter your username: ")
  username = username.strip()

  if len(username) == 0:
    print(bcolors.FAIL + "Username cannot be empty." + bcolors.ENDC)
    continue

  client_socket.send(username.encode())

  message = client_socket.recv(200).decode()
  if len(message) == 0:
    print(bcolors.WARNING + "Server disconnected." + bcolors.ENDC)
    sys.exit(0)
  elif message[9] == "S":
    invalid_username = False
  else:
    print(bcolors.FAIL + message + bcolors.ENDC)




# =================
# ### BG thread ###
# =================
def recieve_message():
  recieving = True
  while recieving:
    try:
      message = client_socket.recv(200).decode()
      if len(message) == 0:
        print(bcolors.WARNING + "Disconnected from server." + bcolors.ENDC)
        os._exit(0)
      else:
        print(message + bcolors.ENDC)
    except OSError:
      break




# ===================
# ### Main thread ###
# ===================
def send_message():
  print("Enter 'help' for commands.")
  sending = True
  while sending:
    message = input(": ")
    if len(message) == 0:
      print(bcolors.WARNING + "Message cannot be empty." + bcolors.ENDC)
      continue

    client_socket.send(message.encode())

    if message == "exit":
      client_socket.close()
      return




# init threads
bg_thread = t.Thread(target=recieve_message, daemon=True)
main_thread = t.Thread(target=send_message)
bg_thread.start()
main_thread.start()

try:
  main_thread.join()
except KeyboardInterrupt:
  print(bcolors.WARNING + "Client closed." + bcolors.ENDC)
except Exception as e:
  print(e)
finally:
  client_socket.close()
