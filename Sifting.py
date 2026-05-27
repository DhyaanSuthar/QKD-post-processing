import numpy as np
import subprocess
import sys
def load_bits(filename):
    with open(filename, 'r') as f:
        s = f.read().strip()
    return np.array([int(c) for c in s], dtype=np.int8)

def save_bits(filename, bit_array):
    with open(filename, 'w') as f:
        f.write(''.join(bit_array.astype(str)))

# -----------------------------
# Load Alice and Bob bitstreams
# -----------------------------
alice_bits = load_bits("test.txt")     # Alice (no errors)
bob_bits   = load_bits("noisy.txt")    # Bob (with errors)

# Load basis choices
abasis = load_bits("abasis.txt")
bbasis = load_bits("bbasis.txt")

# -----------------------------
# Sanity checks
# -----------------------------
if not (len(alice_bits) == len(bob_bits) == len(abasis) == len(bbasis)):
    raise ValueError("All input bitstrings must have equal length")

# -----------------------------
# QKD Sifting
# -----------------------------
mask = (abasis == bbasis)

alice_sifted = alice_bits[mask]
bob_sifted   = bob_bits[mask]

print("Original length:", len(alice_bits))
print("Sifted length  :", len(alice_sifted))
print("Sifting ratio :", len(alice_sifted)/len(alice_bits))

# -----------------------------
# Save outputs
# -----------------------------
save_bits("alice_sifted.txt", alice_sifted)
save_bits("bob_sifted.txt", bob_sifted)

print("Sifted keys saved:")
print(" - alice_sifted.txt")
print(" - bob_sifted.txt")
subprocess.run([sys.executable, "QBER.py"], check=True)