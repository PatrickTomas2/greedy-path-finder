# ============================================================
#  GREEDY ALGORITHM — Huffman Coding
#  Topic: Apply Greedy Algorithms in Programming (Python)
#
#  GREEDY STRATEGY:
#  Always merge the TWO nodes with the LOWEST frequency first.
# ============================================================

import heapq
from collections import Counter

class Node:
    def __init__(self, char, freq):
        self.char  = char
        self.freq  = freq
        self.left  = None
        self.right = None
    def __lt__(self, other):
        return self.freq < other.freq

def build_huffman_tree(text):
    frequency = Counter(text)
    heap = [Node(char, freq) for char, freq in frequency.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        # GREEDY CHOICE: merge two lowest-frequency nodes
        left  = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = Node(None, left.freq + right.freq)
        merged.left  = left
        merged.right = right
        heapq.heappush(heap, merged)

    return heap[0]

def generate_codes(node, prefix="", codebook={}):
    if node is None:
        return
    if node.char is not None:
        codebook[node.char] = prefix
        return
    generate_codes(node.left,  prefix + "0", codebook)
    generate_codes(node.right, prefix + "1", codebook)
    return codebook

def huffman_encode(text):
    root     = build_huffman_tree(text)
    codebook = generate_codes(root, "", {})
    encoded  = "".join(codebook[ch] for ch in text)
    return encoded, codebook

if __name__ == "__main__":
    text = "greedy"
    encoded, codebook = huffman_encode(text)
    print(f"Original text   : {text}")
    print(f"Character codes :")
    for char, code in sorted(codebook.items()):
        print(f"  '{char}' -> {code}")
    print(f"Encoded binary  : {encoded}")
    print(f"Original bits   : {len(text) * 8}  (ASCII, 8 bits/char)")
    print(f"Compressed bits : {len(encoded)}")
