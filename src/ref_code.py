# Solutions from carmen

# ### ================================ relay.py

relay_port(sys.argv[1])
relay_listener_socket = socket(AF_INET, SOCK_STREAM)
relay_listener_socket.bind(("127.0.0.1", relay_port))
relay_listener_scoket.listen(1)
(sender_scoket, sender_addr) = relay_listener_socket.accept()
(reciever_socket, receiver_addr) = relay_listener_socket.accept()
data=sender_scoket.recv(200)
receiver_scoket.send(data)
print("Data relayed:", data.decode())
data=receiver_socket.recv(200)
sender_socket.send(data)
print("Data relayed back: ", data.decode())
sender_socket.close()
receiver_socket.close()
relay_listener_socket.close()

# ### ================================= client.py

relay_port=int(sys.argv[1])
data=sys.argv[2]
sender_socket=socket(AF_INET, SOCK_STREAM)
sender_socket.connect(("127.0.0.1", relay_port))
input("Press enter to start transmissions")
sender_socket.send(data.encode())
print("Data sent: ", data)
data = sender_socket.recv(200)
print("Data received: ", data.decode())
sender_socket.close()

# ### ================================= server.py

if (len(sys.argv) < 2):
  print("Usage: python3 " + sys.argv[0] + " relay_port")
  sys.exit(1)
assert(len(sys.argv) == 2)
relay_port = int(sys.argv[1])
receiver_socket = socket(AF_INET, SOCK_STREAM)
receiver_socket.connect(("127.0.0.1", relay_port))
data = receiver_socket.recv(200)
print("Data received: ", data.decode())
data = bin(int(data.decode()))[2:]
receiver_socket.send(data.encode())
print("Data sent back: ", data)
receiver_socket.close()
