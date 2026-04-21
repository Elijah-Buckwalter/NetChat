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

MODE = int(sys.argv[1])

print("[SERVER STARTING...]")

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


def bits(x): return len(x) * 8


# =========================
# HANDLER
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

        username = conn.recv(1024).decode()
        conn.send(b"@Server: Success")

        print(f"\n[CONNECTED] {username}")

        print("[Encryption Key Established]")
        print("[Key Size]", bits(key), "bits")
        print("[Key (hex)]", key.hex())
        print("-" * 50)

        while True:
            data = conn.recv(4096)
            if not data:
                break

            print("\n[Encrypted Received Message]")
            print("[Ciphertext Size]", bits(data), "bits")
            print("[Ciphertext (hex)]", data.hex())

            msg = decrypt(key, data)

            print("[Decrypted Message]", msg)
            print("[Decrypted Size]", bits(msg.encode()), "bits")

            response = f"{username}: {msg}"

            conn.send(encrypt(key, response))

    finally:
        conn.close()
        print(f"[DISCONNECTED] {username}")


server = socket(AF_INET, SOCK_STREAM)
server.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

server.bind(("127.0.0.1", PORT))
server.listen(1)

print("[ENCRYPTED SERVER READY - 1:1 MODE]")

while True:
    conn, addr = server.accept()
    t.Thread(target=handle, args=(conn,), daemon=True).start()