import numpy as np

# -----------------------------
# Parameters
# -----------------------------
input_file  = "test.txt"      # original bitstring file
output_file = "noisy.txt"      # output with bit-flip errors
p_error = 0.08                 # 10% bit flip probability

# -----------------------------
# Load bitstring
# -----------------------------
with open(input_file, "r") as f:
    bits = f.read().strip()

data = np.array([int(b) for b in bits], dtype=np.int8)

# -----------------------------
# Apply bit-flip noise
# -----------------------------
flips = np.random.rand(len(data)) < p_error
noisy = data ^ flips.astype(np.int8)

# -----------------------------
# Save noisy bitstring
# -----------------------------
with open(output_file, "w") as f:
    f.write("".join(noisy.astype(str)))


num_flips = flips.sum()
print("Noise added successfully.")
print("Total bits:", len(data))
print("Flipped bits:", num_flips)
print("Actual flip rate:", num_flips / len(data))
print("Output saved to:", output_file)
