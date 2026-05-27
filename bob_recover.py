import numpy as np
from scipy.sparse import csr_matrix
from ldpc import BpDecoder
import subprocess
import sys
# -----------------------------
# Solve linear system H p = s over GF(2)
# -----------------------------
def solve_for_p(H_sparse, s):
    H = H_sparse.toarray().astype(np.int8)
    m, n = H.shape

    # Augmented matrix [H | s]
    A = np.concatenate([H, s.reshape(-1, 1)], axis=1)

    row = 0
    pivots = []

    for col in range(n):
        pivot = None
        for r in range(row, m):
            if A[r, col]:
                pivot = r
                break
        if pivot is None:
            continue

        # Swap rows
        A[[row, pivot]] = A[[pivot, row]]
        pivots.append(col)

        # Eliminate other rows
        for r in range(m):
            if r != row and A[r, col]:
                A[r] ^= A[row]

        row += 1
        if row == m:
            break

    # Back-substitution (free vars set to 0)
    p = np.zeros(n, dtype=np.int8)
    for r, c in enumerate(pivots):
        p[c] = A[r, -1]

    return p


# -----------------------------
# Load QC-LDPC matrix H
# -----------------------------
base = np.loadtxt("ldpc_matrix.txt", dtype=int)
Z = 16
mb, nb = base.shape
m = mb * Z
n = nb * Z
k = n - m

H = np.zeros((m, n), dtype=np.int8)
for i in range(mb):
    for j in range(nb):
        shift = base[i, j]
        if shift >= 0:
            for t in range(Z):
                H[i * Z + t, j * Z + (t + shift) % Z] = 1
H = csr_matrix(H)

# -----------------------------
# Load Bob remaining key
# -----------------------------
with open("bob_remaining.txt", "r") as f:
    bits = f.read().strip()

bob = np.array([int(b) for b in bits], dtype=np.int8)
orig_len = len(bob)

# Pad Bob key to full LDPC blocks
num_blocks = int(np.ceil(orig_len / k))
pad_len = num_blocks * k - orig_len
if pad_len > 0:
    bob = np.concatenate([bob, np.zeros(pad_len, dtype=np.int8)])

# -----------------------------
# Load syndrome from Alice
# -----------------------------
with open("syndrome.txt", "r") as f:
    sbits = f.read().strip()

syndrome = np.array([int(b) for b in sbits], dtype=np.int8)


decoder = BpDecoder(H, error_rate=0.08, max_iter=50)

# -----------------------------
# Decode each block
# -----------------------------
decoded_blocks = []

for b in range(num_blocks):
    y = bob[b * k:(b + 1) * k]

    s = syndrome[b * m:(b + 1) * m]

    rx = np.concatenate([y, np.zeros(m, dtype=np.int8)])

    p = solve_for_p(H, s)

    rx_prime = rx ^ p

    decoded_prime = decoder.decode(rx_prime)

    decoded = decoded_prime ^ p

    decoded_blocks.append(decoded[:k].astype(np.int8))

# Concatenate blocks and remove padding
decoded = np.concatenate(decoded_blocks)
decoded = decoded[:orig_len]

# -----------------------------
# Save corrected key
# -----------------------------
with open("bob_corrected.txt", "w") as f:
    f.write("".join(decoded.astype(str)))

print("Reconciliation complete.")
print("bob_corrected.txt saved")
subprocess.run([sys.executable, "toeplitz_seed.py"], check=True)
