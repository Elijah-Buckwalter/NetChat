import sys
import threading
from socket import *


# check the system arguments
if (len(sys.argv) < 2):
    print("Usage: python3 " + sys.argv[0] + " <Simulation_or_OTA>")
    sys.exit(1)
assert(len(sys.argv) == 2)


# init
base_mode = int(sys.argv[1])   # simulation or OTA
relay_port = 55555
buffer_size = 1024


def get_server_ip():
    # simulation mode connects to localhost
    if base_mode == 0:
        return "127.0.0.1"

    # OTA mode connects to user-provided server IP
    while True:
        ip_addr = input("Enter server IP: ").strip()
        if ip_addr:
            return ip_addr
        print("IP cannot be empty.")


def receive_messages(client_socket, stop_event):
    # background receiver so user can type while messages arrive
    try:
        while not stop_event.is_set():
            data = client_socket.recv(buffer_size)
            if not data:
                print("Server disconnected.")
                stop_event.set()
                break
            print(data.decode())
    except OSError:
        stop_event.set()


def main():
    # choose server endpoint based on selected mode
    server_ip = get_server_ip()

    # create TCP client socket and connect to server
    client_socket = socket(AF_INET, SOCK_STREAM)
    client_socket.connect((server_ip, relay_port))

    # send username first so server can identify message sender
    username = input("Enter your username: ").strip()
    if not username:
        username = "Anonymous"
    client_socket.sendall(username.encode())

    local_ip, local_port = client_socket.getsockname()
    print(f"Connected from {local_ip}:{local_port} to {server_ip}:{relay_port}")
    print("Type messages to broadcast to all other clients. Type /quit to exit.")

    # start receiving thread before entering send loop
    stop_event = threading.Event()
    receiver_thread = threading.Thread(
        target=receive_messages,
        args=(client_socket, stop_event),
        daemon=True,
    )
    receiver_thread.start()

    try:
        while not stop_event.is_set():
            message = input()
            # user-controlled graceful exit
            if message.strip() == "/quit":
                break
            if not message.strip():
                continue

            # Feature 1 sender path: send user message to server for broadcasting
            client_socket.sendall(message.encode())
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        # notify receiver thread and close socket
        stop_event.set()
        try:
            client_socket.close()
        except OSError:
            pass


if __name__ == "__main__":
    main()
