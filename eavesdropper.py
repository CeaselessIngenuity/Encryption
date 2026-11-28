import base64
import socket

from cipher import ShiftCipher

PORT = 5000
COMMON = "etaoin shrdlu"


def english_score(text: str) -> int:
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
            ciphertext = base64.b64decode(line).decode("utf-8")
        except Exception:
            print("   (not valid base64, skipping)")
            continue
        print("2. After removing base64:", ciphertext)

        wrong = ShiftCipher(5).decrypt(ciphertext)
        print("3. Guessing a key (5)   :", wrong)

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
