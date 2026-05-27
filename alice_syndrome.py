import numpy as np
from scipy.sparse import csr_matrix
import subprocess
import sys

# -----------------------------
# Load QC-LDPC parity-check matrix H
# -----------------------------
base = np.loadtxt("ldpc_matrix.txt", dtype=int)
Z = 16
mb, nb = base.shape
m = mb * Z
n = nb * Z
k = n - m  # message length per block

H = np.zeros((m, n), dtype=np.int8)
for i in range(mb):
    for j in range(nb):
        shift = base[i, j]
        if shift >= 0:
            for t in range(Z):
                H[i * Z + t, j * Z + (t + shift) % Z] = 1
H = csr_matrix(H)

# -----------------------------
# Load Alice remaining key (after QBER)
# -----------------------------
with open("alice_remaining.txt", "r") as f:
    bits = f.read().strip()

alice = np.array([int(b) for b in bits], dtype=np.int8)
orig_len = len(alice)

num_blocks = int(np.ceil(orig_len / k))
pad_len = num_blocks * k - orig_len
if pad_len > 0:
    alice = np.concatenate([alice, np.zeros(pad_len, dtype=np.int8)])

# -----------------------------
# Compute syndrome per block
# -----------------------------
syndrome_blocks = []

for b in range(num_blocks):
    msg = alice[b * k:(b + 1) * k]

    # form [msg | 0] as full codeword space
    codeword = np.concatenate([msg, np.zeros(m, dtype=np.int8)])

    s = (H @ codeword) % 2
    syndrome_blocks.append(s)

syndrome = np.concatenate(syndrome_blocks)

# -----------------------------
# Save syndrome
# -----------------------------
with open("syndrome.txt", "w") as f:
    f.write("".join(syndrome.astype(str)))

print("Syndrome generated.")
print("Message blocks:", num_blocks)
print("Syndrome length:", len(syndrome))
print("syndrome.txt saved")
subprocess.run([sys.executable, "bob_recover.py"], check=True)
