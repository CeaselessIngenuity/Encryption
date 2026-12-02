from cipher import ShiftCipher, make_cipher, to_wire, from_wire

samples = [
    "hello",
    "",
    "Ana: Hi there!",
    "xyz XYZ wrap-around test ~ }",
    "numbers 123 & symbols !?@#$%^&*()",
    "héllo 😀 accents and emoji",
    "two\nlines",
]

failures = 0

for key in [0, 1, 3, 50, 94, 95, 200, -7]:
    c = ShiftCipher(key)
    for s in samples:
        if c.decrypt(c.encrypt(s)) != s:
            print("FAIL (cipher)", key, repr(s))
            failures += 1

c = make_cipher()
for s in samples:
    if from_wire(c, to_wire(c, s)) != s:
        print("FAIL (wire)", repr(s))
        failures += 1

c3 = ShiftCipher(3)
expected = {"abc": "def", "xyz": "{|}", "Hello, World!": "Khoor/#Zruog$", "~": "\""}
for plain, enc in expected.items():
    if c3.encrypt(plain) != enc:
        print("FAIL (known answer)", repr(plain), "->", repr(c3.encrypt(plain)))
        failures += 1

if c3.encrypt("hello") == "hello":
    print("FAIL: encryption did not change the text")
    failures += 1

print("All tests passed!" if failures == 0 else f"{failures} test(s) failed.")
