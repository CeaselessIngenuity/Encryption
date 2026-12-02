import base64

# KEY (variable names)
# SHARED_KEY  the shift number, same on every client
# plaintext   the readable message
# ciphertext  the scrambled message
# shift       how far each character moves (the key)
# amount      the shift used in one pass (negative = decrypt)
# text        any string passed to _shift_text
# ch          one character
# code        a character's number (its ASCII value)
# result      list of finished characters
# FIRST/LAST  first and last printable characters (32 = space, 126 = ~)
# SIZE        how many characters are in the cycle (95)
# cipher      the cipher object being used
# line        one message as it travels (base64 text)

SHARED_KEY = 3  # both clients must match


class Cipher:  # base class: every cipher needs these two methods
    def encrypt(self, plaintext: str) -> str:
        raise NotImplementedError  # subclasses override this

    def decrypt(self, ciphertext: str) -> str:
        raise NotImplementedError


class ShiftCipher(Cipher):
    FIRST = 32
    LAST = 126
    SIZE = LAST - FIRST + 1

    def __init__(self, shift: int):
        if not isinstance(shift, int):
            raise TypeError("shift must be a whole number")
        self.shift = shift

    def _shift_text(self, text: str, amount: int) -> str:
        result = []
        for ch in text:
            code = ord(ch)
            if self.FIRST <= code <= self.LAST:  # only shift printable characters
                # move to 0-94, add shift, wrap with %, move back
                code = (code - self.FIRST + amount) % self.SIZE + self.FIRST
                result.append(chr(code))
            else:
                result.append(ch)  # leave emoji, newlines etc. alone
        return "".join(result)

    def encrypt(self, plaintext: str) -> str:
        return self._shift_text(plaintext, self.shift)

    def decrypt(self, ciphertext: str) -> str:
        return self._shift_text(ciphertext, -self.shift)  # same thing, reversed


def make_cipher() -> Cipher:
    return ShiftCipher(SHARED_KEY)  # change this line to use another cipher


def to_wire(cipher: Cipher, plaintext: str) -> str:
    # encrypt -> bytes -> base64 -> text
    return base64.b64encode(cipher.encrypt(plaintext).encode("utf-8")).decode("ascii")


def from_wire(cipher: Cipher, line: str) -> str:
    # reverse of to_wire
    return cipher.decrypt(base64.b64decode(line).decode("utf-8"))
