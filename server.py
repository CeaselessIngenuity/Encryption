import socket
import threading

# KEY (variable names)
# HOST          0.0.0.0 = accept connections from any device
# PORT          port the server listens on
# clients       all connected sockets
# clients_lock  lets only one thread change the list at a time
# line          one message (base64 text), never decrypted here
# sender        the socket that sent the message
# client        one connected socket in the loop
# conn          the socket for one client
# addr          that client's (IP, port)
# reader        lets us read a socket one line at a time
# server        the main socket that waits for new clients

HOST = "0.0.0.0"
PORT = 5000

clients = []
clients_lock = threading.Lock()


def broadcast(line: str, sender: socket.socket) -> None:
    # send to everyone except whoever wrote it
    with clients_lock:
        for client in list(clients):  # loop over a copy
            if client is not sender:
                try:
                    client.sendall((line + "\n").encode("utf-8"))
                except OSError:
                    pass  # client left, its own thread cleans up


def handle_client(conn: socket.socket, addr) -> None:
    # one of these runs per client
    print(f"[+] {addr[0]}:{addr[1]} connected")
    reader = conn.makefile("r", encoding="utf-8")
    try:
        for line in reader:
            line = line.strip()
            if line:
                print(f"[{addr[0]}] on the wire: {line}")  # what a spy would see
                broadcast(line, conn)
    except OSError:
        pass
    finally:
        with clients_lock:
            if conn in clients:
                clients.remove(conn)
        conn.close()
        print(f"[-] {addr[0]}:{addr[1]} disconnected")


def main() -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # lets you restart quickly
    server.bind((HOST, PORT))
    server.listen()
    print(f"Server listening on port {PORT}. Press Ctrl+C to stop.")

    try:
        while True:
            conn, addr = server.accept()  # waits here until someone connects
            with clients_lock:
                clients.append(conn)
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        server.close()


if __name__ == "__main__":
    main()
