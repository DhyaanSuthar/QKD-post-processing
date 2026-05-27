import numpy as np
import subprocess
import sys
# -----------------------------
# Utilities
# -----------------------------
def load_bits(filename):
    with open(filename, 'r') as f:
        s = f.read().strip()
    return np.array([int(c) for c in s], dtype=np.int8)

def save_bits(filename, bit_array):
    with open(filename, 'w') as f:
        f.write("".join(bit_array.astype(str)))

# -----------------------------
# Load Alice and Bob keys
# -----------------------------
alice = load_bits("alice_sifted.txt")     # Alice's clean bits
bob   = load_bits("bob_sifted.txt")    # Bob's received bits

if len(alice) != len(bob):
    raise ValueError("Alice and Bob bitstreams must have equal length")

n = len(alice)
print("Total bits available:", n)

# -----------------------------
# Choose 10% subset for QBER
# -----------------------------
reveal_fraction = 0.10
m = int(n * reveal_fraction)

# Publicly agreed random seed for reproducibility
np.random.seed(42)

reveal_indices = np.random.choice(n, m, replace=False)

# Sort indices (optional, just for neatness)
reveal_indices.sort()

# -----------------------------
# Reveal and compare
# -----------------------------
alice_reveal = alice[reveal_indices]
bob_reveal   = bob[reveal_indices]

errors = np.sum(alice_reveal != bob_reveal)
qber = errors / m

print("Revealed bits:", m)
print("Errors found:", errors)
print("Estimated QBER:", qber)

# -----------------------------
# Remove revealed bits
# -----------------------------
mask = np.ones(n, dtype=bool)
mask[reveal_indices] = False

alice_remaining = alice[mask]
bob_remaining   = bob[mask]

print("Remaining bits after reveal:", len(alice_remaining))

# -----------------------------
# Save remaining keys
# -----------------------------
save_bits("alice_remaining.txt", alice_remaining)
save_bits("bob_remaining.txt", bob_remaining)

print("Remaining keys saved:")
print(" - alice_remaining.txt")
print(" - bob_remaining.txt")
subprocess.run([sys.executable, "alice_syndrome.py"], check=True)