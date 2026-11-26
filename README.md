<div align="center">

# 🔐 Cyber Security Sessional

**CSE 406 (Assignment 01) — Cryptography & Secure Communication from Scratch**

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![AES](https://img.shields.io/badge/AES-128%20%7C%20192%20%7C%20256-0F766E?style=for-the-badge)
![Diffie-Hellman](https://img.shields.io/badge/Key%20Exchange-Diffie--Hellman-7C3AED?style=for-the-badge)
![Sockets](https://img.shields.io/badge/Transport-TCP%20Sockets-EA580C?style=for-the-badge)

*From-scratch Python implementations of AES (ECB & CBC), Diffie-Hellman key exchange, encrypted socket messaging, image encryption, and verified binary transfer.*

</div>

---

## ✨ Highlights

- **AES Block Cipher (128 / 192 / 256-bit)** — Full key expansion (10, 12, and 14 rounds), SubBytes, ShiftRows, MixColumns over $\text{GF}(2^8)$, AddRoundKey, PKCS#7 padding, and **ECB / CBC** modes.
- **Diffie-Hellman Key Exchange** — Miller-Rabin primality testing, safe prime generation ($p = 2q + 1$), order-$2q$ generator selection, and performance benchmarking across 128-, 192-, and 256-bit keys.
- **Encrypted Client–Server Channel** — TCP socket communication between Alice and Bob with ephemeral Diffie-Hellman, SHA-256 key derivation, and AES-CBC encrypted payloads.
- **Visual ECB vs. CBC Comparison** — Pixel-level BMP encryption demonstrating pattern leakage in ECB mode versus diffusion in CBC mode.
- **Authenticated File Transfer** — End-to-end 256-bit DH + AES-CBC binary file transmission verified with SHA-256 checksums.

---

## 🔄 Protocol Flow (Task 3 & Bonus Task 2)

```mermaid
sequenceDiagram
    participant Alice as Alice (Client)
    participant Bob as Bob (Server :6666)

    Note over Alice: Generate safe prime p, generator g,<br/>private key a, and A = g^a mod p
    Alice->>Bob: { p, g, A, key_size }
    Note over Bob: Generate private key b<br/>and B = g^b mod p
    Bob-->>Alice: { B }
    Note over Alice,Bob: Shared Secret S = B^a mod p = A^b mod p<br/>AES Key = SHA-256(S)[:key_bytes]
    Note over Alice: Encrypt payload with AES-CBC (IV || C)
    Alice->>Bob: Encrypted Ciphertext
    Note over Bob: Decrypt with AES-CBC & verify plaintext / SHA-256
```

---

## 📁 Repository Structure

| File | Purpose |
| :--- | :--- |
| [`2105152.py`](./2105152.py) | Master runner executing Tasks 1–3 and Bonus Tasks 1–3 sequentially |
| [`2105152_aes.py`](./2105152_aes.py) | AES-128/192/256 core, key expansion, PKCS#7 padding, ECB/CBC modes, and Task 1 demo |
| [`aes_helpers.py`](./aes_helpers.py) | Provided $\text{GF}(2^8)$ lookup tables (`Sbox`, `InvSbox`, `Rcon`, `Mixer`, `InvMixer`, `gf_mult`) |
| [`2105152_dh.py`](./2105152_dh.py) | Safe prime & generator search, Diffie-Hellman primitives, and Task 2 benchmark |
| [`2105152_alice.py`](./2105152_alice.py) | Task 3 TCP client (Alice) performing DH exchange and AES-CBC message transmission |
| [`2105152_bob.py`](./2105152_bob.py) | Task 3 TCP server (Bob) performing DH exchange and AES-CBC message decryption |
| [`2105152_bonus_1.py`](./2105152_bonus_1.py) | Bonus Task 1: Converts an image to 64×64 BMP and encrypts pixels with ECB & CBC |
| [`2105152_bonus_2.py`](./2105152_bonus_2.py) | Bonus Task 2: 256-bit DH + AES-CBC encrypted file transfer with SHA-256 verification |
| [`2105152_bonus_3.py`](./2105152_bonus_3.py) | Bonus Task 3: AES-192 and AES-256 timing benchmarks in CBC and ECB modes |
| [`image.png`](./image.png) | Sample input image for Bonus Task 1 |

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/SudipSaha00002/Cyber-Security-Sessional.git
cd Cyber-Security-Sessional
```

### 2. Install dependencies

```bash
pip install BitVector Pillow matplotlib
```

---

## 💻 Usage

### Run Everything at Once

```bash
python 2105152.py
```

Optionally pass a custom image path for Bonus Task 1:

```bash
python 2105152.py path/to/image.png
```

### Run Individual Tasks

<details>
<summary><strong>Task 1 — AES-128 (CBC &amp; ECB)</strong></summary>

```bash
python -c "import importlib; importlib.import_module('2105152_aes').task_1()"
```

</details>

<details>
<summary><strong>Task 2 — Diffie-Hellman Timing Benchmark (128 / 192 / 256-bit)</strong></summary>

```bash
python 2105152_dh.py
```

</details>

<details>
<summary><strong>Task 3 — Alice &amp; Bob Encrypted Socket Chat</strong></summary>

Start **Bob** (server) first, then run **Alice** (client) in a second terminal:

```bash
# Terminal 1
python 2105152_bob.py

# Terminal 2
python 2105152_alice.py
```

</details>

<details>
<summary><strong>Bonus Task 1 — BMP Image Encryption (ECB vs. CBC)</strong></summary>

```bash
python 2105152_bonus_1.py image.png
```

Outputs `image_ecb.bmp` and `image_cbc.bmp` in the working directory.

</details>

<details>
<summary><strong>Bonus Task 2 — Encrypted File Transfer + SHA-256 Verification</strong></summary>

```bash
python 2105152_bonus_2.py
```

</details>

<details>
<summary><strong>Bonus Task 3 — AES-192 &amp; AES-256 Benchmarks</strong></summary>

```bash
python 2105152_bonus_3.py
```

</details>

---

<div align="center">
  <sub>CSE 406 • Cyber Security Sessional • Student ID: <code>2105152</code></sub>
</div>
<div align="center">

# 🛡️ Cyber Security Sessional

**BUET CSE 406 — Sessional Coursework & Implementations**

![Course](https://img.shields.io/badge/Course-CSE%20406-1E293B?style=for-the-badge)
![Language](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Student ID](https://img.shields.io/badge/ID-2105152-0F766E?style=for-the-badge)

*Lab assignments and cryptographic implementations for **CSE 406: Computer Security Sessional**.*

</div>

---

## 📂 Assignments

| Folder | Topic | Highlights |
| :--- | :--- | :--- |
| [**`Assignment-01/`**](./Assignment-01) | **AES, Diffie-Hellman & Encrypted Sockets** | From-scratch AES-128/192/256 (ECB & CBC), Miller-Rabin & safe-prime Diffie-Hellman, TCP socket messaging, BMP pixel encryption, and SHA-256 verified file transfer |

---

## 🚀 Quick Start

```bash
git clone https://github.com/SudipSaha00002/Cyber-Security-Sessional.git
cd Cyber-Security-Sessional
```

Navigate into an assignment folder (for example, [`Assignment-01/`](./Assignment-01)) and follow its `README.md` for dependencies and run commands.

---

<div align="center">
  <sub>Maintained by <a href="https://github.com/SudipSaha00002">SudipSaha00002</a> • BUET CSE '21</sub>
</div>

