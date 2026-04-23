# Author: Elijah Buckwalter
# Generated With: GPT-4o
# encrypted_Sim_server.py

import sys
import os
import threading as t
import time
from socket import *

from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

PORT = 55555
DEBUG = True

print("[SERVER STARTING...]")

params = dh.generate_parameters(generator=2, key_size=1024)

clients = []  # [(conn, username, key)]

message_count = 0
start_time = time.time()


def derive(shared):
    return HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b'chat'
    ).derive(shared)


def encrypt(key, msg):
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    enc = cipher.encryptor()

    padded = msg.encode()
    padded += b' ' * (16 - len(padded) % 16)

    return iv + enc.update(padded) + enc.finalize()


def decrypt(key, data):
    iv = data[:16]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    dec = cipher.decryptor()
    return (dec.update(data[16:]) + dec.finalize()).decode(errors="ignore")


def bits(x): return len(x) * 8


def broadcast(sender_conn, message):
    dead = []

    for c, uname, k in clients:
        if c == sender_conn:
            continue
        try:
            c.send(encrypt(k, message))
        except:
            dead.append(c)

    for d in dead:
        clients[:] = [x for x in clients if x[0] != d]


def handle(conn):
    global message_count
    username = "unknown"

    try:
        priv = params.generate_private_key()
        pub = priv.public_key()

        conn.send(params.parameter_bytes(
            serialization.Encoding.PEM,
            serialization.ParameterFormat.PKCS3
        ))

        conn.send(pub.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo
        ))

        client_pub = serialization.load_pem_public_key(conn.recv(4096))
        shared = priv.exchange(client_pub)
        key = derive(shared)

        username = conn.recv(1024).decode().strip()
        conn.send(b"@Server: Success")

        clients.append((conn, username, key))

        print(f"[CONNECTED] {username}")

        if DEBUG:
            print("[Encryption Key Established]")
            print("[Key Size]", bits(key), "bits")
            print("[Key (hex)]", key.hex())
            print("-" * 50)

        client_msg_count = 0
        client_start = time.time()

        while True:
            try:
                data = conn.recv(4096)
                if not data:
                    break

                recv_time = time.time()

                msg = decrypt(key, data).strip()

                send_time = time.time()
                latency = (send_time - recv_time) * 1000

                if DEBUG:
                    print("\n[Encrypted RX]")
                    print("[Ciphertext Size]", bits(data), "bits")
                    print("[Latency]", round(latency, 3), "ms")

                if msg == "exit":
                    try:
                        conn.send(encrypt(key, "__EXIT__"))
                    except:
                        pass
                    break

                # =========================
                # RESTORED COMMANDS
                # =========================

                if msg == "help":
                    conn.send(encrypt(key, "@Server: help, list, exit, @user msg"))
                    continue

                if msg == "list":
                    conn.send(encrypt(
                        key,
                        "@Server: " + ", ".join([u for _, u, _ in clients])
                    ))
                    continue

                # =========================
                # @user DIRECT MESSAGE
                # =========================
                if msg.startswith("@"):
                    parts = msg.split()
                    target_name = parts[0][1:]
                    body = " ".join(parts[1:])

                    for c, uname, k in clients:
                        if uname == target_name:
                            c.send(encrypt(k, f"{username}: {body}"))
                            break
                    continue

                client_msg_count += 1
                message_count += 1

                if DEBUG:
                    elapsed = time.time() - client_start
                    msg_rate = client_msg_count / elapsed if elapsed > 0 else 0

                    print("[Decrypted Message]", msg)
                    print("[Client Msg Rate]", round(msg_rate, 2), "msg/sec")

                broadcast(conn, f"{username}: {msg}")

            except:
                break

    finally:
        conn.close()
        clients[:] = [x for x in clients if x[0] != conn]
        print(f"[DISCONNECTED] {username}")


server = socket(AF_INET, SOCK_STREAM)
server.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

server.bind(("0.0.0.0", PORT))
server.listen(5)

print("[ENCRYPTED SERVER READY - MULTI-CLIENT MODE]")

while True:
    conn, addr = server.accept()
    t.Thread(target=handle, args=(conn,), daemon=True).start()