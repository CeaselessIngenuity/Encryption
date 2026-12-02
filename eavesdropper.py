import base64
import socket

from cipher import ShiftCipher

# KEY (variable names)
# PORT        port the server listens on
# COMMON      letters most common in English, used to score guesses
# text        a string to score
# host        server address
# sock        connection to the server
# line        one message from the wire (base64 text)
# ciphertext  the message after removing base64
# wrong       decryption attempt with a wrong key
# candidates  list of (score, shift, guess) for every possible key
# shift       one key being tried (0-94)
# guess       the text produced by that key
# score       how English-looking a guess is (higher = better)

PORT = 5000
COMMON = "etaoin shrdlu"


def english_score(text: str) -> int:
    # count characters that are common in English
    return sum(1 for ch in text.lower() if ch in COMMON)


def main() -> None:
    host = input("Server address (blank for this computer): ").strip() or "127.0.0.1"
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, PORT))
    print("Eavesdropper connected. Listening... (Ctrl+C to stop)\n")

    for line in sock.makefile("r", encoding="utf-8"):
        line = line.strip()
        if not line:
            continue

        print("=" * 60)
        print("1. Raw data on the wire :", line)

        try:
            ciphertext = base64.b64decode(line).decode("utf-8")  # base64 has no key
        except Exception:
            print("   (not valid base64, skipping)")
            continue
        print("2. After removing base64:", ciphertext)

        wrong = ShiftCipher(5).decrypt(ciphertext)  # 5 is a wrong key on purpose
        print("3. Guessing a key (5)   :", wrong)

        # brute force: try every key and rank by how English it looks
        candidates = []
        for shift in range(ShiftCipher.SIZE):
            guess = ShiftCipher(shift).decrypt(ciphertext)
            candidates.append((english_score(guess), shift, guess))
        candidates.sort(reverse=True)

        print("4. Trying ALL keys, best guesses:")
        for score, shift, guess in candidates[:3]:
            print(f"     key {shift:2d} -> {guess}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
    except OSError as e:
        print("Could not connect:", e)
