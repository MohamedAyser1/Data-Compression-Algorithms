import ast
import math


def compress_lz78(data):
    dictionary = {"": 0}
    compressed_data = []

    current = ""
    next_index = 1

    for char in data:
        new_word = current + char

        if new_word in dictionary:
            current = new_word
        else:
            compressed_data.append((dictionary[current], char))

            dictionary[new_word] = next_index
            next_index += 1

            current = ""

    if current:
        compressed_data.append((dictionary[current], ""))

    return compressed_data


def decompress_lz78(compressed_data):
    dictionary = {0: ""}
    decompressed_chars = []

    next_index = 1

    for index, char in compressed_data:

        if index not in dictionary:
            raise ValueError("Invalid dictionary index!")

        word = dictionary[index] + char

        decompressed_chars.append(word)

        dictionary[next_index] = word
        next_index += 1

    return "".join(decompressed_chars)


def calculate_metrics(text, compressed):
    if not text or not compressed:
        return 0, 0, 0, 0, 0.0

    orig_bits = len(text) * 8

    max_index = max(index for index, char in compressed)

    index_bits = max_index.bit_length() if max_index > 0 else 1

    tag_bits = index_bits + 8

    comp_bits = tag_bits * len(compressed)

    orig_bytes = len(text)
    comp_bytes = math.ceil(comp_bits / 8)

    reduction = ((orig_bits - comp_bits) / orig_bits) * 100

    return orig_bytes, comp_bytes, orig_bits, comp_bits, reduction


def print_compression_stats(text, compressed):

    orig_bytes, comp_bytes, orig_bits, comp_bits, reduction = (
        calculate_metrics(text, compressed)
    )

    print("\n--- Compression Statistics ---")
    print(f"Original Text Length  : {len(text)} characters")
    print(f"Original Size        : {orig_bytes} Bytes ({orig_bits} Bits)")
    print("---------------------------------------")
    print(f"Total Tags (Pairs)   : {len(compressed)}")
    print(f"Compressed Size      : {comp_bytes} Bytes ({comp_bits} Bits)")
    print(f"Size Reduction       : {reduction:.2f}%")
    print("---------------------------------------")


def main():

    while True:

        print("\n==================================")
        print(" LZ78 Compression & Decompression ")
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

            compressed = compress_lz78(text)

            print("\n[Compressed Output (List of Pairs)]:")
            print(compressed)

            print_compression_stats(text, compressed)

        elif choice == '2':

            print("\nEnter the compressed list using Python list format:")
            print("Example: [(0, 'A'), (0, 'B'), (1, 'B')]")

            user_input = input("\nCompressed Data: ").strip()

            try:
                compressed_data = ast.literal_eval(user_input)

                if not isinstance(compressed_data, list):
                    raise ValueError("Input must be a list!")

                for item in compressed_data:
                    if (
                        not isinstance(item, tuple)
                        or len(item) != 2
                        or not isinstance(item[0], int)
                        or item[0] < 0
                        or not isinstance(item[1], str)
                        or len(item[1]) > 1
                    ):
                        raise ValueError("Invalid pair format!")

                decompressed = decompress_lz78(compressed_data)

                print("\n[Decompressed Text]:")
                print(decompressed)

            except (ValueError, SyntaxError, TypeError, IndexError):
                print("\nError: Invalid compressed data!")

        elif choice == '3':

            print("\nExiting the program.")
            break

        else:

            print("\nInvalid choice! Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()