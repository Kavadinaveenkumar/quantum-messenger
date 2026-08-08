import streamlit as st
import numpy as np
from qiskit import QuantumCircuit
from qiskit.providers.basic_provider import BasicSimulator

# --- HELPER FUNCTIONS ---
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
            try:
                char_code = int("".join(map(str, byte)), 2)
                chars.append(chr(char_code))
            except ValueError:
                chars.append("?")
    return "".join(chars)

def generate_quantum_key(bits_needed):
    simulator = BasicSimulator()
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

        result = simulator.run(qc).result()
        measured_bit = int(list(result.get_counts().keys())[0])
        bob_results.append(measured_bit)

    # Basis Sifting
    sifted_key = [
        alice_bits[i] 
        for i in range(raw_qubits) 
        if alice_bases[i] == bob_bases[i]
    ]
    return sifted_key[:bits_needed]

def xor_cipher(bits, key):
    return [b ^ k for b, k in zip(bits, key)]

# --- STREAMLIT UI ---
st.set_page_config(page_title="Quantum Messenger", page_icon="💬", layout="wide")

st.title("💬 Quantum-Secured Messenger App")
st.markdown("Send end-to-end encrypted messages protected by **BB84 Quantum Key Distribution**.")

# Session state to store message history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Sidebar for user selection & key management
st.sidebar.header("🔑 Key Management")
if st.sidebar.button("🔄 Generate New Shared Quantum Key"):
    st.session_state.quantum_key = generate_quantum_key(256)
    st.sidebar.success("New 256-bit Quantum Key Established!")

if "quantum_key" not in st.session_state:
    st.session_state.quantum_key = generate_quantum_key(256)

st.sidebar.write("**Current Quantum Key (First 16 bits):**")
st.sidebar.code(st.session_state.quantum_key[:16])

# Messaging Columns
col_sender, col_receiver = st.columns(2)

with col_sender:
    st.subheader("📤 Sender (Alice)")
    message_input = st.text_input("Type your secret message:", value="Meet me at 10 PM")
    
    if st.button("🚀 Send Encrypted Message", type="primary"):
        if message_input:
            msg_bits = text_to_bits(message_input)
            key = st.session_state.quantum_key[:len(msg_bits)]
            
            # Encrypt
            ciphertext_bits = xor_cipher(msg_bits, key)
            ciphertext_display = "".join(map(str, ciphertext_bits[:16])) + "..."
            
            # Store message
            st.session_state.chat_history.append({
                "original": message_input,
                "msg_bits": msg_bits,
                "ciphertext": ciphertext_bits,
                "ciphertext_display": ciphertext_display,
                "key": key
            })

with col_receiver:
    st.subheader("📥 Receiver (Bob) & Interceptor View")

    if not st.session_state.chat_history:
        st.info("No messages sent yet. Type a message as Alice on the left!")
    else:
        latest = st.session_state.chat_history[-1]
        
        st.write("---")
        st.write("📡 **Interception View (What Eve / Public Internet Sees):**")
        st.error(f"Encrypted Bits in Transit: `{latest['ciphertext_display']}`")
        
        st.write("---")
        st.write("🟢 **Bob's Inbox (Possesses Correct Quantum Key):**")
        
        decrypted_bits = xor_cipher(latest["ciphertext"], latest["key"])
        decrypted_text = bits_to_text(decrypted_bits)
        
        st.success(f"Decrypted Message: **{decrypted_text}**")