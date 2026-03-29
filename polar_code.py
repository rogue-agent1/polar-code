#!/usr/bin/env python3
"""Polar code encoder and successive cancellation decoder."""
import sys

def polar_encode(bits, n):
    """Encode using Arikan's polar transform."""
    if n == 1: return bits
    u1 = [(bits[2*i] ^ bits[2*i+1]) for i in range(n//2)]
    u2 = [bits[2*i+1] for i in range(n//2)]
    c1 = polar_encode(u1, n//2)
    c2 = polar_encode(u2, n//2)
    return c1 + c2

def get_frozen(n, k):
    """Get frozen bit positions (simplified — use Bhattacharyya in practice)."""
    return set(range(n - k))

def sc_decode(llr, n, frozen):
    if n == 1:
        if 0 in frozen: return [0]
        return [0 if llr[0] >= 0 else 1]
    half = n // 2
    llr_u = [0]*half
    for i in range(half):
        a, b = llr[i], llr[i+half]
        sign = -1 if (a < 0) != (b < 0) else 1
        llr_u[i] = sign * min(abs(a), abs(b))
    u1 = sc_decode(llr_u, half, {i for i in frozen if i < half})
    llr_l = [0]*half
    for i in range(half):
        llr_l[i] = llr[i+half] + (1 - 2*u1[i]) * llr[i]
    u2 = sc_decode(llr_l, half, {i - half for i in frozen if i >= half})
    return [u1[i] ^ u2[i] for i in range(half)] + u2

def main():
    n, k = 8, 4
    data = [1, 0, 1, 1]
    frozen = get_frozen(n, k)
    bits = [0]*n; j = 0
    for i in range(n):
        if i in frozen: bits[i] = 0
        else: bits[i] = data[j]; j += 1
    encoded = polar_encode(bits, n)
    print(f"Data: {data}, N={n}, K={k}")
    print(f"Encoded: {encoded}")
    llr = [1.0 - 2.0*b for b in encoded]
    decoded = sc_decode(llr, n, frozen)
    info_bits = [decoded[i] for i in range(n) if i not in frozen]
    print(f"Decoded: {info_bits}")
    print(f"Match: {info_bits == data}")

if __name__ == "__main__": main()
