
import os
from collections import Counter
import heapq
import itertools
import json
import struct

def read_input_file(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"The file {file_path} does not exist.")
    with open(file_path, 'rb') as f:
        data = f.read()
    if len(data) == 0:
        raise ValueError("The input file is empty.")
    return data

def calculate_probabilities(data):
    total_symbols = len(data)
    counts = Counter(data)
    probabilities = {symbol: count / total_symbols for symbol, count in counts.items()}
    return counts, probabilities, total_symbols

def filter_symbols_by_pmin(counts, probabilities, p_min):
    filtered_counts = {}
    esc_count = 0
    frequent_symbols = set()
    infrequent_symbols = set()

    for symbol, prob in probabilities.items():
        if prob >= p_min:
            filtered_counts[symbol] = counts[symbol]
            frequent_symbols.add(symbol)
        else:
            esc_count += counts[symbol]
            infrequent_symbols.add(symbol)

    if esc_count > 0:
        filtered_counts['ESC'] = esc_count
    return filtered_counts, frequent_symbols, infrequent_symbols

def build_huffman_tree(filtered_counts):
    heap = []
    counter = itertools.count()
    for symbol, freq in filtered_counts.items():
        count_id = next(counter)
        leaf_node = (freq, count_id, symbol, None, None)
        heapq.heappush(heap, leaf_node)
        
    if len(heap) == 1:
        return heapq.heappop(heap)

    while len(heap) > 1:
        left_child = heapq.heappop(heap)
        right_child = heapq.heappop(heap)
        merged_freq = left_child[0] + right_child[0]
        count_id = next(counter)
        merged_node = (merged_freq, count_id, None, left_child, right_child)
        heapq.heappush(heap, merged_node)
        
    return heapq.heappop(heap) if heap else None

def generate_huffman_codes(root, current_code="", codes=None):
    if codes is None:
        codes = {}
    if root is None:
        return codes

    freq, count_id, symbol, left_child, right_child = root
    if left_child is None and right_child is None:
        if current_code == "":
            codes[symbol] = "0"
        else:
            codes[symbol] = current_code
        return codes

    if left_child is not None:
        generate_huffman_codes(left_child, current_code + "0", codes)
    if right_child is not None:
        generate_huffman_codes(right_child, current_code + "1", codes)
    return codes

def encode_data(data, huffman_codes):
    encoded_bits = []
    for byte in data:
        if byte in huffman_codes:
            encoded_bits.append(huffman_codes[byte])
        else:
            esc_code = huffman_codes['ESC']
            symbol_binary = format(byte, '08b')
            encoded_bits.append(esc_code + symbol_binary)
    return "".join(encoded_bits)

def bitstring_to_bytes(encoded_bits):
    pad_len = (8 - len(encoded_bits) % 8) % 8
    padded_bits = encoded_bits + ('0' * pad_len)
    b = bytearray()
    for i in range(0, len(padded_bits), 8):
        byte_chunk = padded_bits[i:i+8]
        b.append(int(byte_chunk, 2))
    return bytes(b), pad_len

def save_compressed_file(output_path, compressed_bytes, pad_len, huffman_codes):
    json_ready_codes = {str(k): v for k, v in huffman_codes.items()}
    metadata = {'pad_len': pad_len, 'codes': json_ready_codes}
    header_bytes = json.dumps(metadata).encode('utf-8')
    header_size = len(header_bytes)
    
    with open(output_path, 'wb') as f:
        f.write(struct.pack('I', header_size))
        f.write(header_bytes)
        f.write(compressed_bytes)

def read_compressed_file(file_path):
    with open(file_path, 'rb') as f:
        header_size_bytes = f.read(4)
        header_size = struct.unpack('I', header_size_bytes)[0]
        header_bytes = f.read(header_size)
        metadata = json.loads(header_bytes.decode('utf-8'))
        compressed_bytes = f.read()
    return metadata, compressed_bytes

def build_reverse_mapping(codes):
    reverse_mapping = {}
    for symbol_str, code in codes.items():
        if symbol_str == 'ESC':
            reverse_mapping[code] = 'ESC'
        else:
            reverse_mapping[code] = int(symbol_str)
    return reverse_mapping

def bytes_to_bitstring(compressed_bytes, pad_len):
    bit_string = ""
    for byte in compressed_bytes:
        bit_string += format(byte, '08b')
    if pad_len > 0:
        bit_string = bit_string[:-pad_len]
    return bit_string

def decode_data(bit_string, reverse_mapping):
    decoded_bytes = bytearray()
    current_code = ""
    i = 0
    while i < len(bit_string):
        current_code += bit_string[i]
        i += 1
        if current_code in reverse_mapping:
            symbol = reverse_mapping[current_code]
            if symbol == 'ESC':
                original_byte_bits = bit_string[i:i+8]
                decoded_bytes.append(int(original_byte_bits, 2))
                i += 8
            else:
                decoded_bytes.append(symbol)
            current_code = ""
    return bytes(decoded_bytes)

def save_decompressed_file(output_path, decompressed_bytes):
    with open(output_path, 'wb') as f:
        f.write(decompressed_bytes)

def compress_file(input_path, output_path, p_min):
    data = read_input_file(input_path)
    counts, probs, total_len = calculate_probabilities(data)
    filtered_counts, freq_syms, infreq_syms = filter_symbols_by_pmin(counts, probs, p_min)
    huffman_tree = build_huffman_tree(filtered_counts)
    huffman_codes = generate_huffman_codes(huffman_tree)
    encoded_bits = encode_data(data, huffman_codes)
    compressed_bytes, pad_len = bitstring_to_bytes(encoded_bits)
    save_compressed_file(output_path, compressed_bytes, pad_len, huffman_codes)
    
    print(f"\n[+] Compression Done!")
    print(f"Original Size: {len(data)} bytes")
    print(f"Compressed Data Size (Excluding Metadata): {len(compressed_bytes)} bytes")

def decompress_file(input_path, output_path):
    metadata, compressed_bytes = read_compressed_file(input_path)
    reverse_mapping = build_reverse_mapping(metadata['codes'])
    bit_string = bytes_to_bitstring(compressed_bytes, metadata['pad_len'])
    decompressed_bytes = decode_data(bit_string, reverse_mapping)
    save_decompressed_file(output_path, decompressed_bytes)
    print(f"\n[+] Decompression Done! Saved to: {output_path}")


if __name__ == "__main__":
    print("="*40)
    print(" Modified Huffman Compression Tool")
    print("="*40)
    print("1. Compress a file")
    print("2. Decompress a file")
    print("="*40)
    
    choice = input("Enter your choice (1 or 2): ")
    
    if choice == '1':
        input_file = input("Enter the path of the file to compress: ")
        output_file = input("Enter the output file name (e.g., compressed.bin): ")
        p_min = float(input("Enter Minimum Limit of Symbol Probabilities (e.g., 0.05): "))
        
        try:
            compress_file(input_file, output_file, p_min)
        except Exception as e:
            print(f"Error during compression: {e}")
            
    elif choice == '2':
        input_file = input("Enter the path of the compressed file (.bin): ")
        output_file = input("Enter the output file name (e.g., decompressed.txt): ")
        
        try:
            decompress_file(input_file, output_file)
        except Exception as e:
            print(f"Error during decompression: {e}")
            
    else:
        print("Invalid choice. Please run the script again.")