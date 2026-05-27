import numpy as np
import subprocess
import sys


with open("alice_remaining.txt","r") as f:
    bits = f.read().strip()

n = len(bits)


final_len = n // 2


seed_len = n + final_len - 1


seed = np.random.randint(0, 2, seed_len, dtype=np.int8)


with open("toeplitz_seed.txt","w") as f:
    f.write("".join(seed.astype(str)))

print("Toeplitz seed generated.")
print("Seed length:", seed_len)
print("Saved as toeplitz_seed.txt")
subprocess.run([sys.executable, "Privacy amplification.py"], check=True)