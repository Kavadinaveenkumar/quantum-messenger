import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# --- 1. ASCII ENCODING & DECODING HELPERS ---
def text_to_bits(text):
    bits = []
    for char in text:
        bin_val = bin(ord(char))[2:].zfill(8)
        bits.extend([int(b) for b in bin_val])
    return bits

def bits_to_text(bits):
    chars = []
    for i in range(0, len(bits), 8):
        byte = bits[i:i+8]
        if len(byte) == 8:
            char_code = int("".join(map(str, byte)), 2)
            chars.append(chr(char_code))
    return "".join(chars)

# --- 2. QUANTUM KEY DISTRIBUTION (BB84 PROTOCOL) ---
def generate_quantum_key(bits_needed):
    simulator = AerSimulator()
    raw_qubits = bits_needed * 4
    
    alice_bits = np.random.randint(2, size=raw_qubits)
    alice_bases = np.random.randint(2, size=raw_qubits)
    bob_bases = np.random.randint(2, size=raw_qubits)
    bob_results = []

    for i in range(raw_qubits):
        qc = QuantumCircuit(1, 1)

        if alice_bits[i] == 1:
            qc.x(0)
        if alice_bases[i] == 1:
            qc.h(0)

        if bob_bases[i] == 1:
            qc.h(0)
        qc.measure(0, 0)

        result = simulator.run(qc, shots=1).result()
        measured_bit = int(list(result.get_counts().keys())[0])
        bob_results.append(measured_bit)

    # Basis Sifting
    sifted_key = [
        alice_bits[i] 
        for i in range(raw_qubits) 
        if alice_bases[i] == bob_bases[i]
    ]
    return sifted_key[:bits_needed]

# --- 3. BITWISE XOR ENCRYPTION / DECRYPTION ---
def xor_cipher(bits, key):
    return [b ^ k for b, k in zip(bits, key)]

# --- MAIN INTERACTIVE PROGRAM ---
if __name__ == "__main__":
    print("=" * 60)
    print(" 🔐 QUANTUM KEY DISTRIBUTION & XOR ENCRYPTION / DECRYPTION")
    print("=" * 60)

    user_input = input("\nEnter your secret text message: ").strip()
    if not user_input:
        user_input = "SIH2026"
        print(f"(No input detected. Defaulting to message: '{user_input}')")

    # Step 1: Text to Binary
    message_bits = text_to_bits(user_input)
    print(f"\n1. Plaintext Input: '{user_input}'")
    print(f"   Binary Bits ({len(message_bits)} bits): {message_bits}")

    # Step 2: Generate Quantum Key
    print("\n2. Generating Quantum Shared Key via BB84 Simulation...")
    quantum_key = generate_quantum_key(len(message_bits))
    print(f"   Quantum Shared Key: {quantum_key}")

    # Step 3: Encrypt (Alice)
    ciphertext_bits = xor_cipher(message_bits, quantum_key)
    print("\n3. ENCRYPTION (Alice -> Ciphertext):")
    print(f"   Encrypted Ciphertext Bits: {ciphertext_bits}")

    # Step 4: Decrypt (Bob)
    decrypted_bits = xor_cipher(ciphertext_bits, quantum_key)
    restored_text = bits_to_text(decrypted_bits)
    print("\n4. DECRYPTION (Ciphertext -> Bob):")
    print(f"   Decrypted Binary Bits:   {decrypted_bits}")
    print(f"   Restored Plaintext Message: '{restored_text}'")

    print("\n" + "=" * 60)
    if message_bits == decrypted_bits:
        print(" SUCCESS: Decrypted text matches original input perfectly!")
    print("=" * 60)