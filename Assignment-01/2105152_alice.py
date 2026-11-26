import socket
import json
import hashlib
import sys
import os
import random
import importlib


curr_dir = os.path.abspath(__file__)
module_dir = os.path.dirname(curr_dir)

if module_dir not in sys.path:
    sys.path.append(module_dir)

aes = importlib.import_module("2105152_aes")
dh = importlib.import_module("2105152_dh")


def get_secret_key(shared_key, key_size=128):
    secret_key = shared_key.to_bytes(
        (shared_key.bit_length() + 7) // 8,
        "big"
    )

    digest = hashlib.sha256(secret_key).digest()
    key_length = key_size // 8

    return digest[:key_length]

def run_client(host='127.0.0.1', port=6666, key_bits=128, file_path=None):
    print("ALICE (SENDER)\n")
    print(f"Generating Diffie-Hellman parameters ({key_bits}-bit)\n")

    p, g = dh.diffie_hellman_params(key_bits)

    alice_priv = dh.private_key(key_bits)
    alice_pub = dh.public_key(g, alice_priv, p)

    print("Alice's Information")
    print(f"  Prime (p)      : {p}")
    print(f"  Generator (g)  : {g}")
    print(f"  Private Key    : {alice_priv}")
    print(f"  Public Key     : {alice_pub}\n")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))
    print(f"Connected to {host}:{port}\n")

    try:
        # sending Alice's public information
        outgoing = {
            "p": p,
            "g": g,
            "A": alice_pub,
            "key_size": key_bits
        }

        sock.sendall(json.dumps(outgoing).encode())

        incoming = sock.recv(4096).decode()
        bob_info = json.loads(incoming)
        bob_public = bob_info["B"]

        print("Bob's Public Key")
        print(f"  B : {bob_public}\n")

        shared_key = dh.sharedKey(bob_public, alice_priv, p)
        secret_key = get_secret_key(shared_key, key_bits)

        print("Shared Secret Established")
        print(f"  Secret : {shared_key}")
        print(f"  AES Key: {aes.format_hex(secret_key).upper()}\n")

        msg = b"Hello Bob, I am your friend"

        print("Original Message")
        print(f"  IN ASCII : {msg.decode()}")
        print(f"  IN HEX  : {aes.format_hex(msg)}\n")

        encrypted = aes.cbc_encrypt(msg, secret_key)

        print("Encrypted Message")
        print(f"  IN HEX  : {aes.format_hex(encrypted)}")
        print(f"  IN ASCII  : {encrypted.decode('latin-1')}\n")

        packet = {
            "type": "text",
            "ciphertext": encrypted.hex()
        }

        sock.sendall(json.dumps(packet).encode())
        print("Message successfully sent.")

    finally:
        sock.close()
        print("Connection Closed.")

if __name__ == "__main__":
    run_client()
