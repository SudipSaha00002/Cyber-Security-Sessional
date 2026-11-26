import sys
import os
import threading
import time
import importlib

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def run_task1():
    print("TASK 1")
    aes= importlib.import_module("2105152_aes")
    aes.task_1()

def run_task2():
    print("TASK 2")
    dh= importlib.import_module("2105152_dh")
    dh.task_2()

def run_task3():
    print("TASK 3")
  
    bob = importlib.import_module("2105152_bob")
    alice = importlib.import_module("2105152_alice")   
    # print("--- Subtask A: Standard Text Transmission (k=128) ---")
    bob_thread = threading.Thread(target=bob.run_server, args=('127.0.0.1', 6666))
    bob_thread.daemon = True
    bob_thread.start()

    alice.run_client('127.0.0.1', 6666, key_bits=128)
    bob_thread.join(timeout=5)
    print("\n" + "-"*50 + "\n")
    
def run_bonus_task1():
    print("BONUS TASK 1")
    bonus1 = importlib.import_module("2105152_bonus_1")
    custom_path = sys.argv[1] if len(sys.argv) > 1 else None
    bonus1.bonus_task_1(custom_path)

def run_bonus_task2():
    print("BONUS TASK 2")
    bonus2 = importlib.import_module("2105152_bonus_2")
    bonus2.bonus_task_2()

def run_bonus_task3():
    print("BONUS TASK 3")
    bonus3 = importlib.import_module("2105152_bonus_3")
    bonus3.bonus_task_3()

def main():
    run_task1()
    print("\n\n")
    run_task2()
    print("\n\n")
    run_task3()
    print("\n\n")
    run_bonus_task1()
    print("\n\n")
    run_bonus_task2()
    print("\n\n")
    run_bonus_task3()

if __name__ == "__main__":
    main()
