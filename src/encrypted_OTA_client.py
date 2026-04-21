# Author: Elijah Buckwalter
# Generated With: GPT-4o
# encrypted_OTA_client.py

import sys
import os
from socket import *
import threading as t

from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

PORT = 55555

if len(sys.argv) < 2:
    print("Usage: python encrypted_OTA_client.py <0|1>")
    sys.exit(1)

MODE = int(sys.argv[1])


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


# =========================
# CONNECT
# =========================
sock = socket(AF_INET, SOCK_STREAM)

if MODE == 0:
    sock.connect(("127.0.0.1", PORT))
else:
    ip = input("Server IP: ")
    sock.connect((ip, PORT))


# =========================
# KEY EXCHANGE
# =========================
params = serialization.load_pem_parameters(sock.recv(4096))

priv = params.generate_private_key()
pub = priv.public_key()

server_pub = serialization.load_pem_public_key(sock.recv(4096))

sock.send(
    pub.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo
    )
)

shared = priv.exchange(server_pub)
key = derive(shared)


# =========================
# USERNAME
# =========================
username = input("Username: ")
sock.send(username.encode())
print(sock.recv(1024).decode())


# =========================
# RECEIVE THREAD (FIXED)
# =========================
def recv():
    while True:
        try:
            data = sock.recv(4096)
            if not data:
                break

            try:
                msg = decrypt(key, data) if MODE == 1 else data.decode()
                print(msg)
            except Exception as e:
                print("[DECRYPT ERROR]", e)

        except Exception as e:
            print("[RECV ERROR]", e)
            break


# =========================
# SEND THREAD
# =========================
def send():
    while True:
        msg = input(": ")

        try:
            if MODE == 1:
                sock.send(encrypt(key, msg))
            else:
                sock.send(msg.encode())
        except Exception as e:
            print("[SEND ERROR]", e)
            break


t.Thread(target=recv, daemon=True).start()
send()