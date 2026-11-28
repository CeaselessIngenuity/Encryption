import base64

SHARED_KEY = 3


class Cipher:
    def encrypt(self, plaintext: str) -> str:
        raise NotImplementedError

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
            if self.FIRST <= code <= self.LAST:
                code = (code - self.FIRST + amount) % self.SIZE + self.FIRST
                result.append(chr(code))
            else:
                result.append(ch)
        return "".join(result)

    def encrypt(self, plaintext: str) -> str:
        return self._shift_text(plaintext, self.shift)

    def decrypt(self, ciphertext: str) -> str:
        return self._shift_text(ciphertext, -self.shift)


def make_cipher() -> Cipher:
    return ShiftCipher(SHARED_KEY)


def to_wire(cipher: Cipher, plaintext: str) -> str:
    return base64.b64encode(cipher.encrypt(plaintext).encode("utf-8")).decode("ascii")


def from_wire(cipher: Cipher, line: str) -> str:
    return cipher.decrypt(base64.b64decode(line).decode("utf-8"))
