import sys
import os
import time


script_path = os.path.abspath(__file__)
parent = os.path.dirname(script_path)
root = os.path.dirname(parent)

sys.path.append(root)

from functools import lru_cache   # to speed up repeated calculations. for memorization
from aes_helpers import (
    Sbox,
    InvSbox,
    Rcon,
    Mixer,
    InvMixer,
    gf_mult as Gf_mult,
)


def create_matrix(rows, cols, value="0"):
    mat = []
    for _ in range(rows):
        mat.append([value] * cols)
    # print(mat)
    return mat

# for caching key schedules
round_keys = create_matrix(11, 16)
words = create_matrix(4, 44)
mat = create_matrix(4, 4)

# round_keys = create_matrix(15, 16)
# words = create_matrix(4, 60)



# converting 4x4 matrix for column 
def key_block_to_matrix(block):
    mat = [[0] * 4 for _ in range(4)]    # filled with 0s

    for i in range(4):                   # column wise order
        for j in range(4):
            mat[i][j] = block[j * 4 + i]
    # print(mat)
    return mat


@lru_cache(maxsize=None)
def build_round_keys_cached(key_tuple):
    keys = []

    for start in range(0, len(key_tuple), 16):               # key schedule in blocks of 16 bytes
        keys.append(key_block_to_matrix(key_tuple[start:start + 16]))  # slicing 16 bytes
                                                                    # coverting them into a 4x4 round key matrix
    return keys


# caching the last key for scheduling
last_key = None

# building round keys from key schedule data
def build_round_keys(data):
    if not data:
        return last_key     #returning the last scheduled key
    if isinstance(data[0], list):
        return data 
    return build_round_keys_cached(tuple(data))    # converting to tuple to make it hashable


def create_state_matrix(data):
    # if data is string, convert chars to ord values
    if isinstance(data, str):
        byte_val = []
        for ch in data:
            byte_val.append(ord(ch))
    else:
        byte_val = list(data)

    if len(byte_val) > 16:         # truncating to max of 16 bytes
        byte_val = byte_val[:16]

    while len(byte_val) < 16:      # padding with 0 if shorter than 16 bytes
        byte_val.append(0)

    mat = []

    for _ in range(4):
        mat.append([""] * 4)
    count = 0
    # populating columns first then rows
    for j in range(4):
        for i in range(4):
            mat[i][j] = "{:02x}".format(byte_val[count])
            count += 1
    # print(mat)
    return mat


def display_matrix(matrix):
    for i in matrix:
        for j in i:
            if isinstance(j, int):
                print(format(j, "02x"), end=" ")
            else:
                print(j, end=" ")
        print()

def matrix_to_string(mat):
    data = bytearray()

    for j in range(4):     # traversing the matrix col by col
        for i in range(4):
            current = mat[i][j]
        # print(mat)        
            if isinstance(current, int):
                data.append(current)
            else:
                data.append(int(current, 16))

    return data.decode("latin-1")   #using latin-1 encoding to preserve exact values


def bytes_to_matrix(data):
    mat = []
    for _ in range(4):
        mat.append([0] * 4)
    index = 0

    # col first then rows
    for j in range(4):
        for i in range(4):
            mat[i][j] = data[index]
            index += 1
    # print(mat)
    return mat



def matrix_to_bytes(mat):
    data = bytearray()
    for j in range(4):     
        for i in range(4):
            cur = mat[i][j]

            if isinstance(cur, str):
                cur = int(cur, 16)
            data.append(cur)

    return bytes(data)


def add_padding(string):        # for byte utilities
    while len(string) < 16:
        string = "0" + string

    return string

def pkcs7_pad(data: bytes, block_size: int = 16) -> bytes: 
    pad_len = block_size - (len(data) % block_size)
    pad = bytearray(data)

    for _ in range(pad_len):
        pad.append(pad_len)
    return bytes(pad)


def pkcs7_unpad(data: bytes) -> bytes:
    if len(data) == 0:
        raise ValueError("Empty Data")

    block_size = 16
    if len(data) % block_size != 0:
        raise ValueError("Invalid Block Size")
    pad_len = data[-1]

    if pad_len < 1 or pad_len > block_size:
        raise ValueError("Invalid Padding")

    for byte in data[-pad_len:]:  #for ensuring the same padding val
        if byte != pad_len:
            raise ValueError("Failed")

    return data[:-pad_len]


def create_blocks(data, block_size=16):
    if isinstance(data, str):
        data = data.encode()

    blocks = []

    total_blocks = (len(data) + block_size - 1) // block_size
    for block in range(total_blocks):
        start = block * block_size
        end = start + block_size
        blocks.append(data[start:end])

    return blocks

# def convert_ascii_to_hex_string(text):
#     if isinstance(text, str):
#         text = text.encode('latin-1')
#     return text.hex()

# def convert_hex_to_ascii_string(hex_str):
#     return bytes.fromhex(hex_str).decode('latin-1')

def ascii_to_hex(data):
    if isinstance(data, str):
        byte_data = data.encode()
    else:
        byte_data = dat
    return byte_data.hex()


def hex_to_ascii(data):
    byte_data = bytes.fromhex(data)
    string = byte_data.decode("latin-1")

    return string

def xor_values(first, second):
    result = bytearray()
    for x, y in zip(first, second):
        result.append(x ^ y)

    return bytes(result)


def key_expansion(data):
    global last_key
    if isinstance(data, str):
        data = data.encode()

    key_len = len(data)
    if key_len <= 16:
        data = data[:16].ljust(16, b"\x00")
        words_in_key = 4
        rounds = 10
    elif key_len <= 24:
        data = data[:24].ljust(24, b"\x00")
        words_in_key = 6
        rounds = 12
    else:
        data = data[:32].ljust(32, b"\x00")
        words_in_key = 8
        rounds = 14
    total_word = 4 * (rounds + 1)

    words = []

    # initializing the first words in the schedule from the key bytes
    for index in range(words_in_key):
        start = index * 4
        words.append(list(data[start:start + 4]))

    for index in range(words_in_key, total_word):
        temp = words[index - 1][:]

        if index % words_in_key == 0:
            temp = temp[1:] + temp[:1]    #shifting bytes left
            temp = [Sbox[value] for value in temp] #sbox lookup
            temp[0] ^= Rcon[index // words_in_key]

        elif words_in_key == 8 and index % words_in_key == 4:  #for 256bit AES key schedule
            temp = [Sbox[value] for value in temp]

        new_word = []
        for i in range(4):
            new_word.append(words[index - words_in_key][i] ^ temp[i])

        words.append(new_word)

    round_keys = []
    for round_num in range(rounds + 1):
        mat = [[0] * 4 for _ in range(4)]
        #print(mat)

        for i in range(4):
            cur_word = words[round_num * 4 + i]

            for j in range(4):
                mat[j][i] = cur_word[j]

        round_keys.append(mat)
    last_key = round_keys

    expand_key = []

    for word in words:
        expand_key.extend(word)

    return expand_key


def make_round_keys():
    global round_keys, words

    if last_key:
        key_schedule = last_key
    else:
        expand = key_expansion(b"1234567890123456")
        key_schedule = build_round_keys(expand)

    for round_no in range(len(key_schedule)):
        mat = key_schedule[round_no]

        for col in range(4):
            word = round_no * 4 + col

            if word >= len(words[0]):
                continue

            for row in range(4):
                words[row][word] = "{:02x}".format(mat[row][col])

    for round_no in range(min(len(key_schedule), len(round_keys))):
        mat = key_schedule[round_no]
        index = 0

        for col in range(4):
            for row in range(4):
                round_keys[round_no][index] = "{:02x}".format(mat[row][col])
                index += 1


# def make_round_key(round_no):
#     make_round_keys()

# def get_round_keys():
#     make_round_keys()
#     return round_keys


def print_key_hex(data):
    if isinstance(data, str):
        data = data.encode()

    hex_val = []
    for value in data:
        hex_val.append(format(value, "02X"))

    print(" ".join(hex_val))


def print_key_matrix_hex(key_mat):
    display_matrix(key_mat)


def handle_key(data):
    if isinstance(data, str):
        data = data.encode()
    else:
        data = bytes(data)

    length = len(data)

    #truncating key to 16, 24, or 32 bytes
    if length <= 16:
        pad_len = 16 - length
        data += b"\x00" * pad_len
    # data = data[:16].ljust(16, b"\x00")

    elif length <= 24:
        pad_len = 24 - length
        data += b"\x00" * pad_len

    else:
        data = data[:32]

        if len(data) < 32:
            data += b"\x00" * (32 - len(data))

    return data



def substitutive_bytes(mat):
    for i in range(4):
        for j in range(4):
            val = mat[i][j]

            if isinstance(val, str):
                val = int(val, 16)
                mat[i][j] = format(Sbox[val], "02x")
            else:
                mat[i][j] = Sbox[val]
    # print(mat)
    return mat

def shift_row(mat):
    for i in range(1, 4):
        curr_row = mat[i]
        shift = i
        mat[i] = curr_row[shift:] + curr_row[:shift] #left shift
    # print(mat)
    return mat


def inv_shift_row(mat):
    for i in range(1, 4):
        curr_row = mat[i]
        shift = i
        mat[i] = curr_row[-shift:] + curr_row[:-shift] #right shift
    # print(mat)
    return mat


@lru_cache(maxsize=None)
def gf_mult(a, b):
    return Gf_mult(a, b)

# multiplying a single column vector by the AES mixer matrix 
def mix_single_column(column):
    result = []

    for row in range(4):
        val = 0

        for i in range(4):
            val ^= gf_mult(Mixer[row][i], column[i])

        result.append(val)

    return result


def mix_columns(mat):
    for i in range(4):

        column = []
        for j in range(4):
            val = mat[j][i]

            if isinstance(val, str):
                val = int(val, 16)

            column.append(val)

        mix = mix_single_column(column)

        for j in range(4):
            if isinstance(mat[j][i], str):
                mat[j][i] = format(mix[j], "02x")
            else:
                mat[j][i] = mix[j]
    # print(mat)
    return mat


# multiplies a single column vector by the AES invMixer matrix 
def inverse_mix_single_column(column):
    output = []

    for row in range(4):
        val = 0

        for i in range(4):
            val ^= gf_mult(InvMixer[row][i], column[i])

        output.append(val)
    # print(output)
    return output



def inv_mix_columns(mat):
    for i in range(4):
        column = []
        for j in range(4):
            val = mat[j][i]

            if isinstance(val, str):
                val = int(val, 16)

            column.append(val)

        mix = inverse_mix_single_column(column) #unmix the colummn elements
        for j in range(4):
            if isinstance(mat[j][i], str):
                mat[j][i] = format(mix[j], "02x")
            else:
                mat[j][i] = mix[j]
    # print(mat)
    return mat

def inv_substitutive_bytes(mat): 
    for i in range(4):
        for j in range(4):
            val = mat[i][j]
            if isinstance(val, str):
                val = int(val, 16)
                mat[i][j] = format(InvSbox[val], "02x")
            else:
                mat[i][j] = InvSbox[val]
    # print(mat)
    return mat

def add_round_key(mat, round_key):
    for i in range(4):
        for j in range(4):
            mat_val = mat[i][j]
            key_val = round_key[i][j]
            if isinstance(mat_val, str):
                mat_val = int(mat_val, 16)
            if isinstance(key_val, str):
                key_val = int(key_val, 16)
            xor_val = mat_val ^ key_val
            if isinstance(mat[i][j], str):
                mat[i][j] = format(xor_val, "02x")
            else:
                mat[i][j] = xor_val
    # print(mat)
    return mat

# encryption and decryption for round operation
def aes_encrypt_round(mat, round_key):
    mat = substitutive_bytes(mat)
    mat = shift_row(mat)
    mat = mix_columns(mat)
    mat = add_round_key(mat, round_key)
    #print(mat)
    return mat

def aes_decrypt_round(mat, round_key):
    mat = inv_shift_row(mat)
    mat = inv_substitutive_bytes(mat)
    mat = add_round_key(mat, round_key)
    mat = inv_mix_columns(mat)
    #print(mat)
    return mat

# for block operation
def aes_encrypt_block(block, expand_key):
    if isinstance(block, list):
        mat = block
    else:
        mat = bytes_to_matrix(block)

    subkey = build_round_keys(expand_key)
    rounds = len(subkey) - 1
    #print(subkey)
    mat = add_round_key(mat, subkey[0])
    #print(mat)
    for i in range(1, rounds):
        mat = substitutive_bytes(mat)
        mat = shift_row(mat)
        mat = mix_columns(mat)
        mat = add_round_key(mat, subkey[i])
    mat = substitutive_bytes(mat)
    mat = shift_row(mat)
    mat = add_round_key(mat, subkey[rounds])

    if isinstance(block, list):
        return mat
    return matrix_to_bytes(mat)

encrypt = aes_encrypt_block

def aes_decrypt_block(block, expand_key=None):
    if expand_key is None:
        expand_key = last_key
    if isinstance(block, list):
        mat = block
    else:
        mat = bytes_to_matrix(block)
    subkey = build_round_keys(expand_key)
    rounds = len(subkey) - 1
    mat = add_round_key(mat, subkey[rounds])
    for i in range(rounds - 1, 0, -1):
        mat = inv_shift_row(mat)
        mat = inv_substitutive_bytes(mat)
        mat = add_round_key(mat, subkey[i])
        mat = inv_mix_columns(mat)
    mat = inv_shift_row(mat)
    mat = inv_substitutive_bytes(mat)
    mat = add_round_key(mat, subkey[0])
    if isinstance(block, list):
        return mat
    return matrix_to_bytes(mat)


def decrypt(cipher, keys=None):
    return aes_decrypt_block(cipher, keys)


# for message and mode operation
def aes_encrypt_msg(msg, expand_key):
    if isinstance(msg, str):
        msg = msg.encode()
    pad_msg = pkcs7_pad(msg)

    result = bytearray()
    pos = 0

    while pos < len(pad_msg):
        block = pad_msg[pos:pos + 16]
        result.extend(aes_encrypt_block(block, expand_key))
        pos += 16
    return bytes(result)


def aes_decrypt_msg(ciphertext, expand_key):
    if isinstance(ciphertext, str):
        ciphertext = ciphertext.encode()

    result = bytearray()
    pos = 0

    while pos < len(ciphertext):
        block = ciphertext[pos:pos + 16]
        result.extend(aes_decrypt_block(block, expand_key))
        pos += 16

    result = bytes(result)
    return pkcs7_unpad(result)


def aes_encrypt(key, plaintext):
    if isinstance(key, str):
        try:
            data = bytes.fromhex(key)
        except ValueError:
            data = key.encode()
    else:
        data = bytes(key)
    # print("Plaintext", plaintext)
    if isinstance(plaintext, str):
        plain_data = plaintext.encode()
    else:
        plain_data = bytes(plaintext)

    expand_key = key_expansion(data)
    encrypt_data = aes_encrypt_msg(plain_data, expand_key)

    text_output = encrypt_data.decode("latin-1", errors="replace")
    hex_output = encrypt_data.hex()

    return [text_output, hex_output]
def aes_decrypt(key, ciphertext):
    if isinstance(key, str):
        try:
            data = bytes.fromhex(key)
        except ValueError:
            data = key.encode()
    else:
        data = bytes(key)

    # parsing ciphertext representation
    if isinstance(ciphertext, str):
        try:
            is_hex = (
                len(ciphertext) % 2 == 0 and
                all(char in "0123456789abcdefABCDEF" for char in ciphertext)
            )

            if is_hex:
                cipher_data = bytes.fromhex(ciphertext)
            else:
                cipher_data = ciphertext.encode()

        except ValueError:
            cipher_data = ciphertext.encode()
    else:
        cipher_data = bytes(ciphertext)

    expand_key = key_expansion(data)
    decrypt_data = aes_decrypt_msg(cipher_data, expand_key)

    text_output = decrypt_data.decode("latin-1", errors="replace")
    hex_output = decrypt_data.hex()

    return [text_output, hex_output]



def aes_encrypt_cbc(plaintext, key, iv=None):
    if isinstance(plaintext, str):
        plaintext = plaintext.encode()
    # print("Plaintext", plaintext)
    if isinstance(key, str):
        key = key.encode()

    if iv is None:
        iv = os.urandom(16)

    expand_key = key_expansion(key)
    pad = pkcs7_pad(plaintext)

    result = bytearray()
    prev_block = iv
    pos = 0

    while pos < len(pad):
        block = pad[pos:pos + 16]

        block = xor_values(block, prev_block)
        encrypt = aes_encrypt_block(block, expand_key)

        result.extend(encrypt)
        prev_block = encrypt
        pos += 16

    ciphertext = iv + bytes(result)

    return (
        pad.decode("latin-1", errors="replace"),
        ciphertext,
        0.0,
        0.0,
    )

def aes_decrypt_cbc(ciphertext, key):
    if isinstance(ciphertext, str):
        ciphertext = ciphertext.encode()
    if isinstance(key, str):
        key = key.encode()

    # retrieving iv from the first 16 bytes
    iv = ciphertext[:16]
    encrypt = ciphertext[16:]
    expand_key = key_expansion(key)

    result = bytearray()
    prev_block = iv
    pos = 0

    while pos < len(encrypt):
        block = encrypt[pos:pos + 16]

        decrypt = aes_decrypt_block(block, expand_key)
        block = xor_values(decrypt, prev_block)

        result.extend(block)
        prev_block = encrypt[pos:pos + 16] #for chaining the ciphertexts
        pos += 16

    pad = bytes(result)
    plaintext = pkcs7_unpad(pad)
    # print("Plaintext", plaintext)
    return (
        pad.decode("latin-1", errors="replace"),
        plaintext.decode("latin-1", errors="replace"),
        0.0,
    )


# for backward compatibility
def cbc_encrypt(plaintext, key, iv=None):
    _, ciphertext, _, _ = aes_encrypt_cbc(plaintext, key, iv)
    # print("Ciphertext", ciphertext)
    return ciphertext


def cbc_decrypt(ciphertext, key):
    _, plaintext, _ = aes_decrypt_cbc(ciphertext, key)
    # print("Plaintext", plaintext)
    # return plaintext.encode()
    return plaintext.encode("latin-1")


def ecb_encrypt(plaintext, key):
    expand_key = key_expansion(key)
    return aes_encrypt_msg(plaintext, expand_key)


def ecb_decrypt(ciphertext, key):
    expand_key = key_expansion(key)
    return aes_decrypt_msg(ciphertext, expand_key)

# def pad(data):
#     return pkcs7_pad(data)

# def unpad(data):
#     return pkcs7_unpad(data)


def format_hex(data):
    hex_val = []

    for byte in data:
        hex_val.append(format(byte, "02x"))

    return " ".join(hex_val)


def task_1():
    print("==================== AES / CBC ====================\n")
    k = b"BUET CSE21 Batch"
    print("Key:")
    print("In ASCII:", k.decode('ascii'))
    print("In HEX:", format_hex(k).upper())
    print()
    
    plaintext = b"We need picnic"
    print("Plain Text:")
    print("In ASCII:", plaintext.decode('ascii'))
    print("In HEX:", format_hex(plaintext))
    
    pad_cbc = pkcs7_pad(plaintext)
    print("In ASCII (After Padding):", pad_cbc.decode('latin-1'))
    print("In HEX (After Padding):", format_hex(pad_cbc))
    print()
    
    start_t = time.perf_counter()
    adjust_key = handle_key(k)
    subkey = key_expansion(adjust_key)
    schedule_key = (time.perf_counter() - start_t) * 1000
    
    iv = os.urandom(16)
    start_t = time.perf_counter()
    ciphertext_cbc = cbc_encrypt(plaintext, k, iv=iv)
    encrypt_t_cbc = (time.perf_counter() - start_t) * 1000
    
    print("Ciphered Text:")
    print("(IV is the first 16 bytes, followed by the actual ciphertext)")
    print("In HEX:", format_hex(ciphertext_cbc))
    print("In ASCII:", ciphertext_cbc.decode('latin-1').replace('\r', '\\r'))
    print()
    
    start_t = time.perf_counter()
    subkey = key_expansion(adjust_key)
    iv_part = ciphertext_cbc[:16]
    ct_part = ciphertext_cbc[16:]
    decrypted_before_unpad = bytearray()
    prev = iv_part
    block_size = 16

    for index in range(0, len(ct_part), block_size):
        cipher_block = ct_part[index:index + block_size]

        plain_block = aes_decrypt_block(cipher_block, subkey)
        plain_block = xor_values(plain_block, prev)

        decrypted_before_unpad.extend(plain_block)

        prev = cipher_block
    decrypted_before_unpad = bytes(decrypted_before_unpad)
    recovered = pkcs7_unpad(decrypted_before_unpad)
    decrypt_t = (time.perf_counter() - start_t) * 1000
    
    print("Deciphered Text:")
    print("Before Unpadding:")
    print("In HEX:", format_hex(decrypted_before_unpad))
    print("In ASCII:", decrypted_before_unpad.decode('latin-1').replace('\r', '\\r'))
    print("After Unpadding:")
    print("In ASCII:", recovered.decode('ascii'))
    print("In HEX:", format_hex(recovered))
    print()
    
    print("Execution Time Details:")
    print(f"Key Schedule Time: {schedule_key} ms")
    print(f"Encryption Time: {encrypt_t_cbc} ms")
    print(f"Decryption Time: {decrypt_t} ms")
    print()
 
    print("==================== AES / ECB ====================\n")
    print("Key:")
    print("In ASCII:", k.decode('ascii'))
    print("In HEX:", format_hex(k).upper())
    print()
    
    print("Plain Text:")
    print("In ASCII:", plaintext.decode('ascii'))
    print("In HEX:", format_hex(plaintext))
    
    pad_ecb = pkcs7_pad(plaintext)
    print("In ASCII (After Padding):", pad_ecb.decode('latin-1'))
    print("In HEX (After Padding):", format_hex(pad_ecb))
    print()
    
    start_t = time.perf_counter()
    ciphertext_ecb = ecb_encrypt(plaintext, k)
    encrypt_t_ecb = (time.perf_counter() - start_t) * 1000
    
    print("Ciphered Text:")
    print("In HEX:", format_hex(ciphertext_ecb))
    print("In ASCII:", ciphertext_ecb.decode('latin-1').replace('\r', '\\r'))
    print()
    
    start_t = time.perf_counter()
    recovered_ecb = ecb_decrypt(ciphertext_ecb, k)
    decrypt_t_ecb = (time.perf_counter() - start_t) * 1000
    
    print("Deciphered Text:")
    print("Before Unpadding:")
    decrypted_ecb_before_unpad = bytearray()
    step = 16

    for offset in range(0, len(ciphertext_ecb), step):
        block = ciphertext_ecb[offset:offset + step]

        decrypted = aes_decrypt_block(block, subkey)

        decrypted_ecb_before_unpad.extend(decrypted)
    decrypted_ecb_before_unpad = bytes(decrypted_ecb_before_unpad)
    
    print("In HEX:", format_hex(decrypted_ecb_before_unpad))
    print("In ASCII:", decrypted_ecb_before_unpad.decode('latin-1').replace('\r', '\\r'))
    print("After Unpadding:")
    print("In ASCII:", recovered_ecb.decode('ascii'))
    print("In HEX:", format_hex(recovered_ecb))
    print()
    
    print("Execution Time Details:")
    print(f"Key Schedule Time: {schedule_key} ms")
    print(f"Encryption Time: {encrypt_t_ecb} ms")
    print(f"Decryption Time: {decrypt_t_ecb} ms")
    print()






