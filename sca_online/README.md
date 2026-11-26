<div align="center">

# ⏱️ Side-Channel Timing Attack Lab (`sca_online`)

**CSE 406 — Remote HTTP Timing Side-Channel Exploit**

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Attack](https://img.shields.io/badge/Side--Channel-Timing%20Attack-DC2626?style=for-the-badge)
![HTTP](https://img.shields.io/badge/Target-HTTP%20REST%20API-0F766E?style=for-the-badge)

*Automated timing side-channel exploit against a non-constant-time PIN verification service, with statistical averaging and latency visualization.*

</div>

---

## ✨ Overview

This lab demonstrates how non-constant-time string comparison in an authentication endpoint leaks a secret 4-digit PIN one digit at a time:

1. **Timing Measurement (`measure_response_time`)** — Sends `POST` requests to `http://127.0.0.1:5000/verify` with `X-Student-ID` and measures round-trip latency in milliseconds via `time.perf_counter()`.
2. **Noise Reduction (`get_average_timing`)** — Samples each candidate PIN multiple times (`SAMPLES_PER_GUESS = 5`) to smooth out OS scheduling jitter.
3. **Prefix Recovery (`recover_secret_pin`)** — Tests digits `'0'`–`'9'` per position, selects the digit producing the highest average latency spike (or an HTTP `200 OK`), appends it to the known prefix, and verifies the final recovered PIN.
4. **Visualization** — Saves per-position latency bar charts (`Position_1.png` – `Position_4.png`) using `matplotlib`.

---

## 📁 Folder Contents

| File | Description |
| :--- | :--- |
| [`2105152.py`](./2105152.py) | Timing attack exploit script (`STUDENT_ID = "152"`) and latency plotting |
| [`Side_Channel_Timing_Attack_Assignment.docx.pdf`](./Side_Channel_Timing_Attack_Assignment.docx.pdf) | Lab assignment specification and grading rubric |
| [`server_windows.exe`](./server_windows.exe) | Prebuilt target server binary for Windows |
| [`server_mac`](./server_mac) | Prebuilt target server binary for macOS (`chmod +x server_mac`) |
| `server_linux` | Target server binary for Linux *(excluded from Git via `.gitignore` because it is ~129 MB and exceeds GitHub's 100 MB file limit)* |

---

## 🚀 Usage

### 1. Install dependencies

```bash
pip install requests matplotlib
```

### 2. Start the target server

Run the binary matching your OS from inside `sca_online/` (listens on `http://127.0.0.1:5000/verify`):

- **Windows:**
  ```bat
  server_windows.exe
  ```
- **macOS / Linux:**
  ```bash
  chmod +x server_mac   # or server_linux
  ./server_mac          # or ./server_linux
  ```

### 3. Run the timing attack script

In a second terminal inside `sca_online/`:

```bash
cd Cyber-Security-Sessional/sca_online
python 2105152.py
```

This prints the timing measurements per candidate, outputs the recovered 4-digit PIN, and generates `Position_1.png` through `Position_4.png`.
