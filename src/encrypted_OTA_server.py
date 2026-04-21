# Author: Elijah Buckwalter
# Generated With: GPT-4o
# encrypted_OTA_server.py

import sys
import os
import threading as t
from socket import *

from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

# =========================
# CONFIG
# =========================
PORT = 55555

if len(sys.argv) < 2:
    print("Usage: python encrypted_OTA_server.py <0|1>")
    sys.exit(1)

MODE = int(sys.argv[1])

print("[SERVER STARTING...]")

# ⚡ Faster DH (still secure enough for class demo)
params = dh.generate_parameters(generator=2, key_size=1024)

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


# =========================
# SINGLE CLIENT HANDLER
# =========================
def handle(conn):
    try:
        priv = params.generate_private_key()
        pub = priv.public_key()

        # send params
        conn.send(
            params.parameter_bytes(
                serialization.Encoding.PEM,
                serialization.ParameterFormat.PKCS3
            )
        )

        # send server public key
        conn.send(
            pub.public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

        # receive client public key
        client_pub = serialization.load_pem_public_key(conn.recv(4096))

        shared = priv.exchange(client_pub)
        key = derive(shared)

        # username
        username = conn.recv(1024).decode()
        conn.send(b"@Server: Success")

        print(f"[CONNECTED] {username}")

        while True:
            try:
                data = conn.recv(4096)
                if not data:
                    break

                try:
                    msg = decrypt(key, data) if MODE == 1 else data.decode()
                except:
                    continue

                # simple 1–1 behavior
                if msg == "exit":
                    break

                if msg == "list":
                    response = "@Server: single-user session"
                elif msg.startswith("@"):
                    response = f"{username}: {msg}"
                elif msg.startswith("p"):
                    response = f"{username}: {msg[2:]}"
                else:
                    response = f"{username}: {msg}"

                try:
                    conn.send(encrypt(key, response) if MODE == 1 else response.encode())
                except Exception as e:
                    print("[SEND ERROR]", e)
                    break

            except Exception as e:
                print("[RECV LOOP ERROR]", e)
                break

    finally:
        conn.close()
        print(f"[DISCONNECTED] {username}")


# =========================
# SERVER START
# =========================
server = socket(AF_INET, SOCK_STREAM)
server.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

if MODE == 0:
    server.bind(("127.0.0.1", PORT))
else:
    ip = input("Server IP: ")
    server.bind((ip, PORT))

server.listen(1)
print("[ENCRYPTED SERVER READY - 1:1 MODE]")

while True:
    conn, addr = server.accept()
    t.Thread(target=handle, args=(conn,), daemon=True).start()