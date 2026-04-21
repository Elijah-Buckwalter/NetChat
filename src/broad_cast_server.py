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

connected_clients = []
clients_lock = threading.Lock()


def get_bind_ip():
    # simulation mode uses localhost only
    if base_mode == 0:
        return "127.0.0.1"

    # OTA mode binds to the IP entered by the user
    while True:
        ip_addr = input("Enter server IP to bind (example: 192.168.1.10): ").strip()
        if ip_addr:
            return ip_addr
        print("IP cannot be empty.")


def send_to_client(client_socket, text):
    # helper for one outbound send; caller handles cleanup on failure
    try:
        client_socket.sendall(text.encode())
        return True
    except OSError:
        return False


def remove_client(client_socket):
    # remove a disconnected socket from shared client list
    removed_username = "Unknown"
    with clients_lock:
        for i, client in enumerate(connected_clients):
            if client["socket"] is client_socket:
                removed_username = client["username"]
                connected_clients.pop(i)
                break
    return removed_username


def broadcast_message(sender_socket, sender_name, message_text):
    # Feature 1: send one client's message to all other connected clients
    formatted = f"[Broadcast from {sender_name}] {message_text}"

    with clients_lock:
        recipients = [c for c in connected_clients if c["socket"] is not sender_socket]

    for recipient in recipients:
        ok = send_to_client(recipient["socket"], formatted)
        if not ok:
            remove_client(recipient["socket"])


def client_handler(client_socket, username):
    # thread loop: receive from one client and relay to all others
    try:
        while True:
            data = client_socket.recv(buffer_size)
            if not data:
                break

            # ignore empty/whitespace messages
            message_text = data.decode().strip()
            if not message_text:
                continue

            broadcast_message(client_socket, username, message_text)
    except OSError:
        pass
    finally:
        disconnected_user = remove_client(client_socket)
        try:
            client_socket.close()
        except OSError:
            pass

        print(f"Client disconnected: {disconnected_user}")


def main():
    # server startup path for simulation or OTA
    bind_ip = get_bind_ip()

    # create TCP server socket and start listening
    server_socket = socket(AF_INET, SOCK_STREAM)
    server_socket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    server_socket.bind((bind_ip, relay_port))
    server_socket.listen(10)

    print(f"Broadcast server running on {bind_ip}:{relay_port}")
    print("Waiting for client connections...")

    try:
        while True:
            # accept a new client and read username first
            client_socket, client_addr = server_socket.accept()
            username_data = client_socket.recv(buffer_size)
            username = username_data.decode().strip() if username_data else "Anonymous"
            if not username:
                username = "Anonymous"

            # shared state update protected by lock
            with clients_lock:
                connected_clients.append(
                    {"socket": client_socket, "username": username, "addr": client_addr}
                )

            print(f"Client connected: {username} from {client_addr[0]}:{client_addr[1]}")

            # one thread per client so multiple clients can chat concurrently
            thread = threading.Thread(
                target=client_handler,
                args=(client_socket, username),
                daemon=True,
            )
            thread.start()
    except KeyboardInterrupt:
        print("\nShutting down broadcast server...")
    finally:
        # close all active client sockets before shutdown
        with clients_lock:
            for client in connected_clients:
                try:
                    client["socket"].close()
                except OSError:
                    pass
            connected_clients.clear()
        server_socket.close()


if __name__ == "__main__":
    main()
