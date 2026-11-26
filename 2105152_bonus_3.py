import os
import sys
import time
import os
import importlib


current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)
script_path = os.path.abspath(__file__)
script_folder = os.path.dirname(script_path)

sys.path.append(script_folder)

module_name = "2105152_aes"
aes = importlib.import_module(module_name)



def large_key_bits(key_size):
    print(f"==================== AES / CBC (Key Size: {key_size} bits) ====================\n")
    
    # Generate random key and plaintext
    if key_size == 192:
        k = b"BUET CSE21 Batch"
    elif key_size == 256:
        k = b"BUET CSE21 Batch"
    else :
        raise ValueError("Invalid Key Size")    
        
    plaintext = b"We need picnic"
    
    print("Key:")
    print("In ASCII:", k.decode('ascii', errors='replace'))
    print("In HEX:", aes.format_hex(k).upper())
    print()
    
    print("Plain Text:")
    print("In ASCII:", plaintext.decode('ascii'))
    print("In HEX:", aes.format_hex(plaintext))
    
    padded = aes.pkcs7_pad(plaintext)
    print("In ASCII (After Padding):", padded.decode('latin-1'))
    print("In HEX (After Padding):",aes.format_hex(padded))
    print()
    
    start_t = time.perf_counter()
    adjust_key = aes.handle_key(k)
    subkey = aes.key_expansion(adjust_key)
    schedule_key = (time.perf_counter() - start_t) * 1000
    
    iv = os.urandom(16)
    start_t = time.perf_counter()
    ciphertext_cbc = aes.cbc_encrypt(plaintext, k, iv=iv)
    encrypt_t_cbc = (time.perf_counter() - start_t) * 1000
    
    print("Ciphered Text:")
    print("(IV is the first 16 bytes, followed by the actual ciphertext)")
    print("In HEX:", aes.format_hex(ciphertext_cbc))
    print("In ASCII:", ciphertext_cbc.decode('latin-1').replace('\r', '\\r'))
    print()
    
    start_t = time.perf_counter()
    pad_str, plain_str, _ = aes.aes_decrypt_cbc(ciphertext_cbc, k)
    recovered_padded = pad_str.encode("latin-1")
    unpad = plain_str.encode("latin-1")
    decrypt_t_cbc = (time.perf_counter() - start_t) * 1000
    
    print("Deciphered Text:")
    print("Before Unpadding:")
    print("In HEX:", aes.format_hex(recovered_padded))
    print("In ASCII:", recovered_padded.decode('latin-1').replace('\r', '\\r'))
    print("After Unpadding:")
    print("In ASCII:", unpad.decode('ascii'))
    print("In HEX:", aes.format_hex(unpad))
    print()

    print("Execution Time Details:")
    print(f"Key Schedule Time: {schedule_key:.6f} ms")
    print(f"Encryption Time: {encrypt_t_cbc:.6f} ms")
    print(f"Decryption Time: {decrypt_t_cbc:.6f} ms")
    print()
    
    print(f"==================== AES / ECB (Key Size: {key_size} bits) ====================\n")
    print("Key:")
    print("In ASCII:", k.decode('ascii', errors='replace'))
    print("In HEX:", aes.format_hex(k).upper())
    print()

    print("Plain Text:")
    print("In ASCII:", plaintext.decode('ascii'))
    print("In HEX:", aes.format_hex(plaintext))

    padded = aes.pkcs7_pad(plaintext)
    print("In ASCII (After Padding):", padded.decode('latin-1'))
    print("In HEX (After Padding):",aes.format_hex(padded))
    print()
    
    start_t = time.perf_counter()
    adjust_key = aes.handle_key(k)
    subkey = aes.key_expansion(adjust_key)
    schedule_key = (time.perf_counter() - start_t) * 1000


    start_t = time.perf_counter()
    ciphertext_ecb = aes.ecb_encrypt(plaintext, k)
    encrypt_t_ecb = (time.perf_counter() - start_t) * 1000
    
    print("Ciphered Text:")
    print("In HEX:", aes.format_hex(ciphertext_ecb))
    print("In ASCII:", ciphertext_ecb.decode('latin-1').replace('\r', '\\r'))
    print()
    
    start_t = time.perf_counter()
    expand_key = aes.key_expansion(aes.handle_key(k))
    decrypted_ecb_before_unpad = bytearray()
    step = 16
    for offset in range(0, len(ciphertext_ecb), step):
        block = ciphertext_ecb[offset:offset + step]
        decrypted = aes.aes_decrypt_block(block, expand_key)
        decrypted_ecb_before_unpad.extend(decrypted)
    recovered_padded_ecb = bytes(decrypted_ecb_before_unpad)
    unpadded_ecb = aes.pkcs7_unpad(recovered_padded_ecb)
    decrypt_t_ecb = (time.perf_counter() - start_t) * 1000
    
    print("Deciphered Text:")
    print("Before Unpadding:")
    print("In HEX:", aes.format_hex(recovered_padded_ecb))
    print("In ASCII:", recovered_padded_ecb.decode('latin-1').replace('\r', '\\r'))
    print("After Unpadding:")
    print("In ASCII:", unpadded_ecb.decode('ascii'))
    print("In HEX:", aes.format_hex(unpadded_ecb))
    print()

    
    print("Execution Time Details:")
    print(f"Key Schedule Time: {schedule_key:.6f} ms")
    print(f"Encryption Time: {encrypt_t_ecb:.6f} ms")
    print(f"Decryption Time: {decrypt_t_ecb:.6f} ms")
    print()

def bonus_task_3():

    large_key_bits(192)
    print("\n\n")
    large_key_bits(256)


if __name__ == "__main__":
    bonus_task_3()
