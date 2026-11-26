import random
import time


def is_prime(n, k=20):
    if n < 2 or (n % 2 == 0 and n != 2):
        return n == 2

    d = n - 1
    s = 0
    while not d % 2:
        d //= 2
        s += 1

    for _ in range(k):                   # Miller-Rabin primality test 
        a = random.randint(2, n - 2)
        x = pow(a, d, n)

        if x != 1 and x != n - 1:
            for _ in range(s - 1):
                x = (x * x) % n
                if x == n - 1:
                    break
            else:
                return False

    return True


def generate_prime(bits, k=20):
    min = 2 ** (bits - 1)
    max = (2 ** bits) - 1

    while True:
        val = random.randint(min, max)
        if val % 2 == 0:
            val += 1

        if is_prime(val, k):
            return val

        

# prime p = 2*q + 1 where q is also prime
def generate_safe_prime(bits, k=20):
    min = 2 ** (bits - 2)
    max = 2 ** (bits - 1) - 1

    while True:
        q_val = random.randint(min, max)

        if q_val % 2 == 0:
            q_val += 1

        if is_prime(q_val, k):
            p_val = 2 * q_val + 1

            if is_prime(p_val, k):
                return p_val

# keeping for backward compatibility
def make_safe_prime(bits):
    while True:
        q_val = random.randint(2**(bits-2) + 1, 2**(bits-1) - 1) | 1
        if is_prime(q_val):
            p_val = 2 * q_val + 1
            if is_prime(p_val):
                return p_val, q_val

# divisors of 2q are 1, 2, q, 2q
# we want g to have order 2q, so g^2 != 1 (mod p) and g^q != 1 (mod p)

def getBaseGenerator(p):
    
    q = (p - 1) // 2          # prime p = 2q + 1 must divide p-1 = 2q

    while True:
        g = random.randint(2, p - 2)
                                # rejecting the values that generate smaller subgroups
        if pow(g, 2, p) == 1:   #divisors of 2q are 1, 2, q, 2q
            continue
        if pow(g, q, p) == 1:   #order of g to have order 2q
            continue

        return g



# keeping it for backward compatibility
def search_generator(p, q):
    return getBaseGenerator(p)


def private_key(bits):
    minimum = 2 ** (bits - 1)
    maximum = (2 ** bits) - 1
    return random.randrange(minimum, maximum + 1)


def public_key(g, secret, p):
    return pow(g, secret, p)


def sharedKey(received_key, secret, p):
    return pow(received_key, secret, p)


def diffie_hellman_params(bit_size):
    p_val = generate_safe_prime(bit_size)
    # print("p_val: ", p_val)
    g_val = getBaseGenerator(p_val)
    # print("g_val: ", g_val)
    return p_val, g_val


# for a single trial execution
def diffie_hellman(p, g, key_size):
    a = private_key(key_size)
    # print("a: ", a)
    b = private_key(key_size)
    # print("b: ", b)


    start = time.perf_counter()
    A = public_key(g, a, p)                             #Alice's public value A
    timeA = (time.perf_counter() - start) * 1000
    # print("timeA: ", timeA)

    start = time.perf_counter()
    B = public_key(g, b, p)                             #Bob's public value B
    timeB = (time.perf_counter() - start) * 1000
    # print("timeB: ", timeB)

    start = time.perf_counter()
    secretA = sharedKey(B, a, p)                        #Alice's shared secret
    secret_time = (time.perf_counter() - start) * 1000
    # print("secretA: ", secretA)
    
    secretB = sharedKey(A, b, p)                        #Bob's shared secret
    # print("secretB: ", secretB)

    if secretA == secretB:
        # print("Keys match successfully!")
        pass
    else:
        print("Mismatch")


    return timeA, timeB, secret_time


def task_2():

    random.seed(42)

    key_sizes = [128, 192, 256]
    N = 5
    result = {}

    for bits in key_sizes:
        p, g = diffie_hellman_params(bits)

        total_a = 0.0
        total_b = 0.0
        total_shared = 0.0

        for _ in range(N):
            time_a, time_b, time_shared = diffie_hellman(p, g, bits)

            total_a += time_a
            total_b += time_b
            total_shared += time_shared

        result[bits] = {
            "public_a": total_a / N,
            "public_b": total_b / N,
            "shared": total_shared / N
        }

    print("-" * 55)
    print("     K      |          Computation Time For          ")
    print("            ----------------------------------------")
    print("            |     A      |     B      |  Shared Key  ")
    print("-" * 55)

    for bits in key_sizes:
        print(
            f"    {bits:<3}     |  "
            f"{result[bits]['public_a']:.6f}  |  "
            f"{result[bits]['public_b']:.6f}  |  "
            f"{result[bits]['shared']:.6f}"
        )

    print("-" * 55)
    print()


if __name__ == "__main__":
    task_2()