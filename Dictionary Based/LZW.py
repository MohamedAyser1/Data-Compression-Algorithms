import ast
import math


def compress_lzw(data):
    if not data:
        return [], {}

    alphabet = sorted(set(data))

    dictionary = {char: index for index, char in enumerate(alphabet)}
    next_code = len(dictionary)

    compressed_data = []
    current = ""

    for char in data:
        new_word = current + char

        if new_word in dictionary:
            current = new_word
        else:
            compressed_data.append(dictionary[current])

            dictionary[new_word] = next_code
            next_code += 1

            current = char

    if current:
        compressed_data.append(dictionary[current])

    return compressed_data, dictionary

def decompress_lzw(compressed_data, alphabet):
    if not compressed_data:
        return ""

    dictionary = {
        index: char
        for index, char in enumerate(alphabet)
    }

    next_code = len(dictionary)

    if compressed_data[0] not in dictionary:
        raise ValueValueError("Invalid first code!")

    current = dictionary[compressed_data[0]]
    decompressed_chars = [current]

    for code in compressed_data[1:]:

        if code in dictionary:
            word = dictionary[code]

        elif code == next_code:
            word = current + current[0]

        else:
            raise ValueError("Invalid compressed code!")

        decompressed_chars.append(word)

        dictionary[next_code] = current + word[0]
        next_code += 1

        current = word

    return "".join(decompressed_chars)

def calculate_metrics(text, compressed, dictionary):

    if not text or not compressed:
        return 0, 0, 0, 0, 0.0

    orig_bits = len(text) * 8

    max_code = max(compressed)

    code_bits = max_code.bit_length() if max_code > 0 else 1

    comp_bits = code_bits * len(compressed)

    orig_bytes = len(text)
    comp_bytes = math.ceil(comp_bits / 8)

    reduction = ((orig_bits - comp_bits) / orig_bits) * 100

    return orig_bytes, comp_bytes, orig_bits, comp_bits, reduction

def print_compression_stats(text, compressed, dictionary):

    orig_bytes, comp_bytes, orig_bits, comp_bits, reduction = (
        calculate_metrics(text, compressed, dictionary)
    )

    print("\n--- Compression Statistics ---")
    print(f"Original Text Length  : {len(text)} characters")
    print(f"Original Size        : {orig_bytes} Bytes ({orig_bits} Bits)")
    print("---------------------------------------")
    print(f"Total Codes          : {len(compressed)}")
    print(f"Dictionary Size      : {len(dictionary)} entries")
    print(f"Compressed Size      : {comp_bytes} Bytes ({comp_bits} Bits)")
    print(f"Size Reduction       : {reduction:.2f}%")
    print("---------------------------------------")

def main():

    while True:

        print("\n==================================")
        print(" LZW Compression & Decompression ")
        print("==================================")
        print("1. Compress Text")
        print("2. Decompress List")
        print("3. Exit")

        choice = input("\nSelect an option (1/2/3): ").strip()

        if choice == '1':

            text = input("\nEnter the text to compress: ")

            if not text:
                print("\nError: Text cannot be empty!")
                continue

            compressed, dictionary = compress_lzw(text)

            # Initial alphabet is required for decompression
            alphabet = sorted(set(text))

            print("\n[Initial Alphabet]:")
            print(alphabet)

            print("\n[Compressed Output (List of Codes)]:")
            print(compressed)

            print("\n[Dictionary]:")
            for word, code in dictionary.items():
                print(f"{code} : {repr(word)}")

            print_compression_stats(text, compressed, dictionary)

        elif choice == '2':

            print("\nEnter the initial alphabet as a Python list:")
            print("Example: ['A', 'B']")

            alphabet_input = input("\nInitial Alphabet: ").strip()

            print("\nEnter the compressed codes as a Python list:")
            print("Example: [0, 1, 2, 3]")

            compressed_input = input("\nCompressed Data: ").strip()

            try:
                alphabet = ast.literal_eval(alphabet_input)
                compressed_data = ast.literal_eval(compressed_input)

                if not isinstance(alphabet, list) or not isinstance(compressed_data, list):
                    raise ValueError("Alphabet and compressed data must be Python lists.")

                decompressed_text = decompress_lzw(compressed_data, alphabet)
                print("\n[Decompressed Text]:")
                print(decompressed_text)

            except (SyntaxError, ValueError) as error:
                print(f"\nError: {error}")

        elif choice == '3':
            print("\nExiting...")
            break

        else:
            print("\nInvalid option. Please select 1, 2, or 3.")

if __name__ == "__main__":
    main()