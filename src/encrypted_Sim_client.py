# Author: Elijah Buckwalter
# Generated With: GPT-4o
# encrypted_Sim_client.py

import sys
import os
from socket import *
import threading as t
import time

from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

PORT = 55555
MODE = int(sys.argv[1])

DEBUG = True
running = True

sent_count = 0
recv_count = 0
start_time = time.time()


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

    encrypted = iv + enc.update(padded) + enc.finalize()

    if DEBUG:
        print("[ENCRYPT DEBUG]")
        print("[IV SIZE]", len(iv) * 8, "bits")
        print("[PLAINTEXT SIZE]", len(msg.encode()) * 8, "bits")
        print("[CIPHERTEXT SIZE]", len(encrypted) * 8, "bits")
        print("[CIPHERTEXT HEX]", encrypted.hex())

    return encrypted


def decrypt(key, data):
    iv = data[:16]
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    dec = cipher.decryptor()

    plaintext = (dec.update(data[16:]) + dec.finalize()).decode(errors="ignore")

    if DEBUG:
        print("[DECRYPT DEBUG]")
        print("[IV SIZE]", len(iv) * 8, "bits")
        print("[CIPHERTEXT SIZE]", len(data) * 8, "bits")
        print("[PLAINTEXT SIZE]", len(plaintext.encode()) * 8, "bits")
        print("[PLAINTEXT]", plaintext)

    return plaintext


def bits(x): return len(x) * 8


# =========================
# CONNECT
# =========================
sock = socket(AF_INET, SOCK_STREAM)

if MODE == 0:
    sock.connect(("127.0.0.1", PORT))
else:
    sock.connect((input("Server IP: "), PORT))


# =========================
# KEY EXCHANGE
# =========================
params = serialization.load_pem_parameters(sock.recv(4096))

priv = params.generate_private_key()
pub = priv.public_key()

server_pub = serialization.load_pem_public_key(sock.recv(4096))

sock.send(pub.public_bytes(
    serialization.Encoding.PEM,
    serialization.PublicFormat.SubjectPublicKeyInfo
))

shared = priv.exchange(server_pub)
key = derive(shared)


# =========================
# USERNAME
# =========================
username = input("Username: ")
sock.send(username.encode())
print(sock.recv(1024).decode())


# =========================
# RECEIVE THREAD
# =========================
def recv():
    global running, recv_count
    while running:
        try:
            data = sock.recv(4096)
            if not data:
                break

            recv_time = time.time()
            msg = decrypt(key, data)

            recv_count += 1

            if DEBUG:
                elapsed = time.time() - start_time
                rate = recv_count / elapsed if elapsed > 0 else 0

                print("[RX RATE]", round(rate, 2), "msg/sec")

            print(msg)

        except:
            break

    running = False


# =========================
# SEND THREAD
# =========================
def send():
    global running, sent_count
    while running:
        try:
            msg = input(": ")

            send_time = time.time()
            sock.send(encrypt(key, msg))
            latency = (time.time() - send_time) * 1000

            sent_count += 1

            if DEBUG:
                elapsed = time.time() - start_time
                rate = sent_count / elapsed if elapsed > 0 else 0

                print("[SEND LATENCY]", round(latency, 3), "ms")
                print("[TX RATE]", round(rate, 2), "msg/sec")

            if msg == "exit":
                running = False
                break

        except:
            break

    try:
        sock.shutdown(SHUT_RDWR)
    except:
        pass

    try:
        sock.close()
    except:
        pass


t.Thread(target=recv, daemon=True).start()
send()