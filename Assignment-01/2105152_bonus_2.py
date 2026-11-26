import os
import sys
import socket
import json
import hashlib
import threading
import time
import importlib

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)
script_path = os.path.abspath(__file__)
script_folder = os.path.dirname(script_path)

sys.path.append(script_folder)

module_name = "2105152_aes"
aes = importlib.import_module(module_name)

dh = importlib.import_module("2105152_dh")


def get_secret_key(shared_key, key_bits=128):
    secret_key = shared_key.to_bytes(
        (shared_key.bit_length() + 7) // 8,
        "big"
    )

    digest = hashlib.sha256(secret_key).digest()
    key_length = key_bits // 8

    return digest[:key_length]


def cal_sha256(file_path):
    sha = hashlib.sha256()

    with open(file_path, "rb") as file:
        chunk_size = 4096

        while True:
            data = file.read(chunk_size)

            if len(data) == 0:
                break

            sha.update(data)

    return sha.hexdigest()


def bob_server(host, port, output_file):
    # print(f"Waiting for Alice on {host}:{port}...\n")

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((host, port))
        server_socket.listen(1)

        conn, address = server_socket.accept()
        # print(f"Bob is connected to {address}")
        data = conn.recv(4096).decode("utf-8")
        info = json.loads(data)

        p = info["p"]
        g = info["g"]
        alice_public = info["A"]
        key_bits = info.get("key_bits", 256)

        # print(f"Bob received {key_bits}-bit key information.")
        bob_priv = dh.private_key(key_bits)
        bob_pub = dh.public_key(g, bob_priv, p)

        # sending Bob's public key to Alice
        reply = {"B": bob_pub}
        conn.sendall(json.dumps(reply).encode("utf-8"))

        shared_key = dh.sharedKey(alice_public, bob_priv, p)
        secret_key = get_secret_key(shared_key, key_bits)
        encrypted_data = b""

        while True:
            packet = conn.recv(65536)
            if not packet:
                break
            encrypted_data += packet

        # print(f"Bob received {len(encrypted_data)} bytes.")

        decrypted_data = aes.cbc_decrypt(encrypted_data, secret_key)
        with open(output_file, "wb") as file:
            file.write(decrypted_data)

        # print("Bob saved the file successfully.")

        conn.close()

    finally:
        server_socket.close()
        # print("Connection Closed.")


def alice_client(host, port, input_file, key_bits=256):
    # print("Alice (SENDER)\n")
    # print(f"Generating Diffie-Hellman parameters ({key_bits}-bit)\n")

    p, g = dh.diffie_hellman_params(key_bits)

    alice_priv = dh.private_key(key_bits)
    alice_pub = dh.public_key(g, alice_priv, p)

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((host, port))

    # print(f"Alice connected to {host}:{port}")

    try:
        # sending Alice's public information
        data = {
            "p": p,
            "g": g,
            "A": alice_pub,
            "key_size": key_bits
        }

        client_socket.sendall(json.dumps(data).encode("utf-8"))

        response = client_socket.recv(4096).decode("utf-8")
        reply = json.loads(response)

        bob_pub = reply["B"]
        shared_key = dh.sharedKey(bob_pub, alice_priv, p)
        secret_key = get_secret_key(shared_key, key_bits)

        # print(f"Alice is reading {input_file}")

        with open(input_file, "rb") as file:
            file_bytes = file.read()

        # print(f"Alice read {len(file_bytes)} bytes.")
        encrypted_data = aes.cbc_encrypt(file_bytes, secret_key)

        # print("Alice is sending encrypted file...")

        client_socket.sendall(encrypted_data)

        # print("Alice sent the file successfully.")

    finally:
        client_socket.close()
        # print("Connection closed.")


def bonus_task_2():
    # print("BONUS TASK 2\n")

    host = "127.0.0.1"
    port = 6666
    input_file = "CSE406_Assignment_v2.pdf"

    if not os.path.exists(input_file):
        input_file = "image_comparison.png"

    if not os.path.exists(input_file):
        input_file = "test_dummy_file.dat"

        with open(input_file, "wb") as file:
            text = b"Hello world. "
            file.write(text * 1000)

    extension = os.path.splitext(input_file)[1]
    output_file = "received_file" + extension

    if os.path.isfile(output_file):
        os.remove(output_file)
    server_thread = threading.Thread(
        target=bob_server,
        args=(host, port, output_file)
    )

    server_thread.start()

    alice_client(host, port, input_file, 256)
    server_thread.join()

    if os.path.exists(output_file):

        original_hash = cal_sha256(input_file)
        received_hash = cal_sha256(output_file)

        print("Original :", original_hash)
        print("Received :", received_hash)

        if original_hash == received_hash:
            print("Both files are same.")
        else:
            print("The transferred file is different.")

    else:
        print("ERROR")

if __name__ == "__main__":
    bonus_task_2()
