import socket
import threading

from cipher import make_cipher, to_wire, from_wire

# KEY (variable names)
# PORT    port the server listens on
# sock    connection to the server
# cipher  the cipher object being used
# reader  lets us read the socket one line at a time
# line    one incoming message (base64 text)
# host    server address
# name    your chat name
# text    what you typed
# wire    your encrypted message, ready to send
# e       the connection error

PORT = 5000


def receive_loop(sock: socket.socket, cipher) -> None:
    # runs in the background so messages show up while you type
    reader = sock.makefile("r", encoding="utf-8")
    try:
        for line in reader:
            line = line.strip()
            if not line:
                continue
            try:
                # \r goes back to the line start so the message doesn't mix with the prompt
                print(f"\r{from_wire(cipher, line)}\n> ", end="", flush=True)
            except Exception:
                print("\r[could not decrypt a message - wrong key?]\n> ", end="", flush=True)
    except OSError:
        pass
    print("\nDisconnected from server.")


def main() -> None:
    host = input("Server address (blank for this computer): ").strip() or "127.0.0.1"
    name = input("Your name: ").strip() or "anonymous"

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((host, PORT))
    except OSError as e:
        print(f"Could not connect to {host}:{PORT} ({e})")
        return

    cipher = make_cipher()
    threading.Thread(target=receive_loop, args=(sock, cipher), daemon=True).start()

    print("Connected! Type a message and press Enter. Type 'quit' to leave.")
    try:
        while True:  # sending loop
            text = input("> ")
            if text.strip().lower() == "quit":
                break
            if text.strip():
                wire = to_wire(cipher, f"{name}: {text}")  # name is encrypted too
                sock.sendall((wire + "\n").encode("utf-8"))  # newline ends the message
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        sock.close()


if __name__ == "__main__":
    main()
