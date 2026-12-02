# Encryption
# Encrypted Chatroom

A simple chatroom you run in the terminal, written in Python. Messages are encrypted on the sender's computer and only decrypted on the receiver's. The cipher is its own class, so you can swap it for a different one without changing the chat code.

> **Educational project.** The ciphers are written from scratch for learning. They are not secure, so don't use them for anything real.

## How a message travels

```
Sender                      Server                       Receiver
type message
encrypt
base64 encode
send one line   ------->    print line (ciphertext)
                            pass it to other clients -->  base64 decode
                                                          decrypt
                                                          show message
```

The server never has the key. All it sees is ciphertext, the same thing someone spying on the network would see.

| File | What it does |
|---|---|
| `cipher.py` | The `Cipher` base class, `ShiftCipher`, `make_cipher()` and the base64 helpers. Change this file to change the encryption |
| `server.py` | Takes connections and passes each message on to the other clients |
| `client.py` | Encrypts what you type and decrypts what you receive |
| `eavesdropper.py` | A spy that listens to the chat without knowing the key |
| `test_cipher.py` | Checks that `decrypt(encrypt(x))` gives back `x` |

`ShiftCipher` shifts each printable ASCII character (space up to `~`) by a key number and loops back to the start when it runs out: `code = (code - 32 + shift) % 95 + 32`. To try another cipher, make a class that extends `Cipher` and has `encrypt` and `decrypt`, then change the one line in `make_cipher()`.

## Design notes

**Base64:** every message is sent as one line, and the newline at the end is how the server and clients know a message is over. The problem is that ciphertext can have any character in it, including a newline, or even raw bytes that aren't text at all. Base64 turns any data into 64 safe characters, so a message is always exactly one line, whatever cipher is used. Hex would also work, but it makes the data twice as big (base64 only adds about a third). Sending the length first and then raw bytes is more efficient, but it's more code and harder to read when debugging. Base64 also comes with Python already. It isn't encryption. There's no key, and anyone can undo it straight away.

**Server can't read anything:** if the server had the key, one hacked computer would expose every chat. So only the clients have it.

**Swappable ciphers:** the chat only ever calls `encrypt` and `decrypt`, so any class with those two methods works. That means a weak cipher and a stronger one can sit in the same file and be switched with one line.

**UTF-8:** sockets send bytes, not text, so strings get converted on both ends. UTF-8 handles every language and emoji, so accented and non-English letters don't turn into garbage.

**Threads:** the server uses one thread per client so everyone can talk at once. The client uses a background thread to receive, so new messages show up while you're typing.

**Shifting all printable characters:** if only letters were shifted, numbers, punctuation and spaces would stay readable and word lengths would leak. Shifting the whole printable range hides all of it and keeps the output readable.

## Running it

You need Python 3 and nothing else. On Mac or Linux, use `python3` if `python` doesn't work.

1. Run `python server.py` and leave it open.
2. Run `python client.py` in a second terminal. Press Enter at the address prompt and pick a name.
3. Run `python client.py` in a third terminal with a different name, then chat. Type `quit` to leave.

To use two devices, connect them to the same network and type the server computer's IP address at the client's address prompt (`ipconfig` on Windows shows it). You might need to allow Python through the firewall for port 5000.

To run the tests: `python test_cipher.py`

### Watching an attacker

Start `python eavesdropper.py` before anyone chats. For each message it shows the raw line, the text after removing base64, a failed guess with the wrong key, and the best results from trying all 95 keys.

## Weaknesses

- There are only 95 keys, so the spy cracks the cipher almost instantly.
- The key is hardcoded and shared. There's no key exchange.
- Nothing checks who is sending a message or whether it was changed on the way. Sender names are just text.
- The server can still see who connects, when, and how long the messages are.

## Next steps

A cipher that uses a keyword (Vigenère style), key exchange, and a GUI.

## License

MIT. See `LICENSE`.
