import numpy as np
import subprocess
import sys
# -----------------------------
# Load reconciled key
# (Alice uses alice_remaining.txt)
# (Bob uses bob_corrected.txt)
# -----------------------------
with open("bob_corrected.txt","r") as f:
    bits = f.read().strip()

key = np.array([int(b) for b in bits], dtype=np.int8)
n = len(key)

print("Input key length:", n)

final_len = n // 2
print("Final key length:", final_len)

# -----------------------------
# Load Toeplitz seed
# -----------------------------
with open("toeplitz_seed.txt","r") as f:
    s = f.read().strip()

seed = np.array([int(b) for b in s], dtype=np.int8)

expected_len = n + final_len - 1
if len(seed) != expected_len:
    raise ValueError("Seed length does not match required Toeplitz dimensions")

print("Toeplitz seed loaded.")

# -----------------------------
# Apply Toeplitz hash
# -----------------------------
final_key = np.zeros(final_len, dtype=np.int8)

for i in range(final_len):
    # dot product mod 2
    final_key[i] = np.sum(seed[i:i+n] * key) % 2


with open("final_key.txt","w") as f:
    f.write("".join(final_key.astype(str)))

print("Privacy amplification complete.")
print("final_key.txt saved")
subprocess.run([sys.executable, "privacy_alice.py"], check=True)