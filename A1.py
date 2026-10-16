import ast
import math

def longest_match(data, cur, window_size, look_window_size):

    search_start = max(0, cur - window_size)
    search_window = data[search_start : cur]
    look_window = data[cur : cur + look_window_size]

    best_pos = 0
    best_len = 0

    for match_len in range(1, len(look_window) + 1):
        substring = look_window[: match_len]
        idx = search_window.rfind(substring)

        if idx != -1:
            best_len = match_len
            best_pos = len(search_window) - idx
        else:
            break
    next_char_pos = cur + best_len
    next_char = data[next_char_pos] if next_char_pos < len(data) else ''

    return best_pos, best_len, next_char

def compress_lz77(data, window_size = 20, look_window_size = 10):
    compressed_data = []
    cur = 0
    n = len(data)

    while cur < n:
        position, length, next_char = longest_match(data, cur, window_size, look_window_size)
        compressed_data.append((position, length, next_char))
        cur += length + 1

    return compressed_data

def decompress_lz77(compressed_data):
    decompressed_chars = []
    
    for position, length, next_char in compressed_data:
        if position > 0:
            start_pos = len(decompressed_chars) - position
            for i in range(length):
                decompressed_chars.append(decompressed_chars[start_pos + i])
                
        if next_char:
            decompressed_chars.append(next_char)
            
    return "".join(decompressed_chars)

def calculate_metrics(text, compressed):
    if not text or not compressed:
        return 0, 0, 0, 0, 0.0

    orig_bits = len(text) * 8
    
    max_pos = max(p for p, l, c in compressed)
    max_len = max(l for p, l, c in compressed)
    
    pos_bits = max_pos.bit_length() if max_pos > 0 else 1
    len_bits = max_len.bit_length() if max_len > 0 else 1
    
    tag_bits = pos_bits + len_bits + 8
    comp_bits = tag_bits * len(compressed)
    
    orig_bytes = len(text)
    comp_bytes = math.ceil(comp_bits / 8)
    reduction = ((orig_bits - comp_bits) / orig_bits) * 100

    return orig_bytes, comp_bytes, orig_bits, comp_bits, reduction

def print_compression_stats(text, compressed):
    orig_bytes, comp_bytes, orig_bits, comp_bits, reduction = calculate_metrics(
        text, compressed
    )

    print("\n--- Compression Statistics ---")
    print(f"Original Text Length : {len(text)} characters")
    print(f"Original Size        : {orig_bytes} Bytes ({orig_bits} Bits)")
    print("---------------------------------------")
    print(f"Total Tags (Triplets): {len(compressed)}")
    print(f"Compressed Size      : {comp_bytes} Bytes ({comp_bits} Bits)")
    print(f"Size Reduction       : {reduction:.2f}%")
    print("---------------------------------------")

def main():
    while True:
        print("\n==================================")
        print(" LZ77 Compression & Decompression ")
        print("==================================")
        print("1. Compress Text")
        print("2. Decompress List")
        print("3. Exit")
        
        choice = input("\nSelect an option (1/2/3): ").strip()
        
        if choice == '1':
            text = input("\nEnter the text to compress: ")
            compressed = compress_lz77(text)
            print("\n[Compressed Output (List of Triplets)]:")
            print(compressed)
            print_compression_stats(text, compressed)
            
        elif choice == '2':
            print("\nEnter the compressed list using Python list format:")
            print("Example: [(0, 0, 'A'), (1, 1, 'B'), (2, 1, 'A')]")
            user_input = input("\nCompressed Data: ").strip()
            
            try:
                compressed_data = ast.literal_eval(user_input)
                decompressed = decompress_lz77(compressed_data)
                print("\n[Decompressed Text]:")
                print(decompressed)
            except Exception:
                print("\nError: Invalid format! Please enter a valid Python list of tuples.")
                
        elif choice == '3':
            print("\nExiting the program.")
            break
        else:
            print("\nInvalid choice! Please enter 1, 2, or 3.")
        
if __name__ == "__main__":
    main()
