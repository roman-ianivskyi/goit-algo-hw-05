import timeit


def boyer_moore_search(text, pattern):
    """
    Boyer-Moore search implementation with both Bad Character and Good Suffix rules.
    """
    n = len(text)
    m = len(pattern)
    if m == 0:
        return 0

    # pre-processing
    bad_char_table = {char: m - 1 - i for i, char in enumerate(pattern[:-1])}
    bad_char_table.setdefault(pattern[-1], m)

    good_suffix_table = compute_good_suffix_table(pattern)

    # search
    i = 0
    while i <= n - m:
        j = m - 1  # pattern

        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1

        if j < 0:
            return i  # match

        # bad character shift
        char_mismatch = text[i + m - 1]
        shift_bc = bad_char_table.get(char_mismatch, m)

        # good suffix shift
        shift_gs = good_suffix_table[j + 1]

        shift = max(shift_bc, shift_gs)
        i += shift

    return -1


def compute_good_suffix_table(pattern):
    """
    Computes the good-suffix shift table for the Boyer-Moore algorithm.
    """
    m = len(pattern)
    good_suffix = [0] * (m + 1)

    border = find_border_lengths(pattern[::-1])
    for i in range(m + 1):
        good_suffix[i] = m - border[m]

    for i in range(1, m + 1):
        j = m - border[i]
        good_suffix[j] = min(good_suffix[j], m - i)

    return good_suffix


def find_border_lengths(pattern):
    """
    Computes a table of border lengths for a pattern.
    """
    m = len(pattern)
    border = [0] * (m + 1)
    i = 0
    j = 1
    while j < m:
        if pattern[i] == pattern[j]:
            i += 1
            j += 1
            border[j] = i
        else:
            if i > 0:
                i = border[i]
            else:
                j += 1
    return border


def compute_lps(pattern):
    """
    Computes the Longest Prefix Suffix (LPS) array for KMP algorithm.
    """
    lps = [0] * len(pattern)
    length = 0
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1

    return lps


def kmp_search(main_string, pattern):
    """
    Knuth-Morris-Pratt (KMP) pattern searching algorithm.
    """
    M = len(pattern)
    N = len(main_string)

    lps = compute_lps(pattern)

    i = j = 0

    while i < N:
        if pattern[j] == main_string[i]:
            i += 1
            j += 1
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1

        if j == M:
            return i - j

    return -1  # no match


def polynomial_hash(s, base=256, modulus=101):
    """
    Повертає поліноміальний хеш рядка s.
    """
    n = len(s)
    hash_value = 0
    for i, char in enumerate(s):
        power_of_base = pow(base, n - i - 1) % modulus
        hash_value = (hash_value + ord(char) * power_of_base) % modulus
    return hash_value


def rabin_karp_search(main_string, substring):
    """
    Algorithm Rabin-Karp for substring search.
    """
    substring_length = len(substring)
    main_string_length = len(main_string)

    base = 256
    modulus = 101

    substring_hash = polynomial_hash(substring, base, modulus)
    current_slice_hash = polynomial_hash(
        main_string[:substring_length], base, modulus)

    h_multiplier = pow(base, substring_length - 1) % modulus

    for i in range(main_string_length - substring_length + 1):
        if substring_hash == current_slice_hash:
            if main_string[i:i+substring_length] == substring:
                return i

        if i < main_string_length - substring_length:
            current_slice_hash = (current_slice_hash -
                                  ord(main_string[i]) * h_multiplier) % modulus
            current_slice_hash = (
                current_slice_hash * base + ord(main_string[i + substring_length])) % modulus
            if current_slice_hash < 0:
                current_slice_hash += modulus

    return -1


def run_comparison(content, pattern, text_name):
    """Runs and prints comparison results for a given text and patterns."""
    print(f"\n--- Analysis for '{text_name}' ---")

    print(f"\nSearching for pattern: '{pattern}'")
    bm_time_e = timeit.timeit(lambda: boyer_moore_search(
        content, pattern), number=10)
    kmp_time_e = timeit.timeit(lambda: kmp_search(
        content, pattern), number=10)
    rk_time_e = timeit.timeit(lambda: rabin_karp_search(
        content, pattern), number=10)

    print(f"Boyer-Moore: {bm_time_e:.6f} seconds")
    print(f"KMP:         {kmp_time_e:.6f} seconds")
    print(f"Rabin-Karp:  {rk_time_e:.6f} seconds")

    fastest_existing = min([("Boyer-Moore", bm_time_e), ("KMP",
                           kmp_time_e), ("Rabin-Karp", rk_time_e)], key=lambda x: x[1])
    print(f"Fastest: {fastest_existing[0]}")


def read_text_file(filepath, encoding='utf-8'):
    """Read and return content of a text file."""
    with open(filepath, 'r', encoding=encoding) as file:
        return file.read()


if __name__ == "__main__":
    # test search
    raw = "Цей алгоритм часто використовується в текстових алгредакторах та системах пошуку для ефективного знаходження підрядка в тексті."

    pattern = "алгр"

    print(kmp_search(raw, pattern))
    print(boyer_moore_search(raw, pattern))
    print(rabin_karp_search(raw, pattern))
    print("\n" + "="*50)

    try:
        # Read the two files
        article1_content = read_text_file('стаття 1.txt', encoding='cp1251')
        article2_content = read_text_file('стаття 2.txt')

        print(article1_content[:100])
        print(article2_content[:100])
        print("\n" + "="*50)

        article1_existing_pattern = 'Пошук стрибками'
        article2_existing_pattern = 'Час доступу до окремого елементу в обох випадках сталий'

        non_existant_pattern = 'казочка про зайчика'

        print(kmp_search(article1_content, article1_existing_pattern))
        print(kmp_search(article1_content, non_existant_pattern))
        print(boyer_moore_search(article1_content, article1_existing_pattern))
        print(boyer_moore_search(article1_content, non_existant_pattern))
        print(rabin_karp_search(article1_content, article1_existing_pattern))
        print(rabin_karp_search(article1_content, non_existant_pattern))
        print("\n" + "="*50)

        print(kmp_search(article2_content,
                         article2_existing_pattern))
        print(kmp_search(article2_content, non_existant_pattern))
        print(boyer_moore_search(article2_content,
                                 article2_existing_pattern))
        print(boyer_moore_search(article2_content, non_existant_pattern))
        print(rabin_karp_search(article2_content,
                                article2_existing_pattern))
        print(rabin_karp_search(article2_content, non_existant_pattern))

        print("\n" + "="*50)

        # Run comparison for each text file
        run_comparison(
            article1_content, article1_existing_pattern, 'Article 1')
        run_comparison(
            article1_content, non_existant_pattern, 'Article 1')

        run_comparison(
            article2_content, article2_existing_pattern, 'Article 2')
        run_comparison(
            article2_content, non_existant_pattern, 'Article 2')

    except FileNotFoundError:
        print("Error: text files should be in the samee directory as this script.")
    except Exception as e:
        print(f"An error occurred: {e}")
