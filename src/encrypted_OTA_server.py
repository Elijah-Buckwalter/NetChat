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

PORT = 55555
DEBUG = False

print("[SERVER STARTING...]")

params = dh.generate_parameters(generator=2, key_size=1024)

clients = []  # [(conn, username, key)]


# =========================
# CRYPTO
# =========================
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


# =========================
# BROADCAST
# =========================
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


# =========================
# HANDLE CLIENT
# =========================
def handle(conn):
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

        while True:
            try:
                data = conn.recv(4096)
                if not data:
                    break

                msg = decrypt(key, data).strip()

                if msg == "exit":
                    # 🔴 SAFE EXIT: DO NOT ASSUME SOCKET IS STILL ALIVE
                    try:
                        conn.send(encrypt(key, "__EXIT__"))
                    except:
                        pass
                    break

                if msg == "help":
                    conn.send(encrypt(key,
                        "@Server: help, list, exit, @user msg"
                    ))
                    continue

                if msg == "list":
                    conn.send(encrypt(key,
                        "@Server: " + ", ".join([u for _, u, _ in clients])
                    ))
                    continue

                if msg.startswith("@"):
                    parts = msg.split()
                    target_name = parts[0][1:]
                    body = " ".join(parts[1:])

                    for c, uname, k in clients:
                        if uname == target_name:
                            c.send(encrypt(k, f"{username}: {body}"))
                            break
                    continue

                broadcast(conn, f"{username}: {msg}")

            except:
                break

    finally:
        conn.close()
        clients[:] = [x for x in clients if x[0] != conn]
        print(f"[DISCONNECTED] {username}")


# =========================
# SERVER START
# =========================
server = socket(AF_INET, SOCK_STREAM)
server.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

server.bind(("0.0.0.0", PORT))
server.listen(5)

print("[ENCRYPTED SERVER READY - MULTI-CLIENT MODE]")

while True:
    conn, addr = server.accept()
    t.Thread(target=handle, args=(conn,), daemon=True).start()