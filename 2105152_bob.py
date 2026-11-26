import socket
import json
import hashlib
import sys
import os
import importlib

current_file = os.path.abspath(__file__)
project_dir = os.path.dirname(current_file)

if project_dir not in sys.path:
    sys.path.append(project_dir)

aes = importlib.import_module("2105152_aes")
dh = importlib.import_module("2105152_dh")

def get_secret_key(secret, key_size=128):
    length = (secret.bit_length() + 7) // 8
    data = secret.to_bytes(length, byteorder="big")

    digest = hashlib.sha256(data).digest()

    key_bytes = key_size // 8
    secret_key = digest[:key_bytes]

    return secret_key


def run_server(host='127.0.0.1', port=6666):
    print("BOB (RECEIVER)\n")

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server_socket.bind((host, port))
    server_socket.listen(1)

    print(f"Waiting for Alice on {host}:{port}...\n")

    conn, addr = server_socket.accept()
    print(f"Alice connected from {addr}\n")

    try:
        #receiving parameters from Alice
        data = conn.recv(4096).decode()
        alice_data = json.loads(data)

        p = alice_data["p"]
        g = alice_data["g"]
        alice_pub = alice_data["A"]
        bits = alice_data.get("key_size", 128)

        print("Received from Alice")
        print(f"  Prime (p)      : {p}")
        print(f"  Generator (g)  : {g}")
        print(f"  Public Key (A) : {alice_pub}")
        print(f"  Key Size       : {bits} bits\n")

    
        bob_priv = dh.private_key(bits)
        bob_pub = dh.public_key(g, bob_priv, p)

        print("Bob's Information")
        print(f"  Private Key : {bob_priv}")
        print(f"  Public Key  : {bob_pub}\n")

        conn.sendall(json.dumps({"B": bob_pub}).encode())

        shared_key = dh.sharedKey(alice_pub, bob_priv, p)
        secret_key = get_secret_key(shared_key, bits)

        print("Shared Secret")
        print(f"  Secret : {shared_key}")
        print(f"  AES Key: {aes.format_hex(secret_key).upper()}\n")

        received = bytearray()

        while True:
            packet = conn.recv(65536)
            if len(packet) == 0:
                break
            received.extend(packet)

        msg = json.loads(received.decode())

        cipher = bytes.fromhex(msg["ciphertext"])
        msg_type = msg.get("type", "text")

        print("Encrypted Data Received")
        print(f"  Type : {msg_type}")
        print(f"  IN HEX  : {aes.format_hex(cipher[:64])} ...\n")

        plaintext = aes.cbc_decrypt(cipher, secret_key)

        print("Recovered Plaintext")
        print(f"  IN ASCII : {plaintext.decode('ascii')}")
        print(f"  IN HEX  : {aes.format_hex(plaintext)}\n")

    finally:
        conn.close()
        server_socket.close()
        print("Connection closed.")

if __name__ == "__main__":
    run_server()
