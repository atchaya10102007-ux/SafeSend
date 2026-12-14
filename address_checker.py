def rol(value, n):
    return ((value << n) | (value >> (64 - n))) & 0xFFFFFFFFFFFFFFFF


def keccak256(data):
    # Ethereum use panra hash. Short input (136 bytes-ku kammi) mattum.
    block = bytearray(data) + bytearray(136 - len(data))
    block[len(data)] ^= 0x01
    block[135] ^= 0x80
    A = [[0] * 5 for _ in range(5)]
    for i in range(17):
        A[i % 5][i // 5] = int.from_bytes(block[8 * i:8 * i + 8], "little")

    R = 1
    for _ in range(24):
        C = [A[x][0] ^ A[x][1] ^ A[x][2] ^ A[x][3] ^ A[x][4] for x in range(5)]
        D = [C[(x - 1) % 5] ^ rol(C[(x + 1) % 5], 1) for x in range(5)]
        A = [[A[x][y] ^ D[x] for y in range(5)] for x in range(5)]
        x, y = 1, 0
        current = A[x][y]
        for t in range(24):
            x, y = y, (2 * x + 3 * y) % 5
            current, A[x][y] = A[x][y], rol(current, ((t + 1) * (t + 2) // 2) % 64)
        for y in range(5):
            T = [A[x][y] for x in range(5)]
            for x in range(5):
                A[x][y] = T[x] ^ (~T[(x + 1) % 5] & T[(x + 2) % 5])
        for j in range(7):
            R = ((R << 1) ^ ((R >> 7) * 0x71)) % 256
            if R & 2:
                A[0][0] ^= 1 << ((1 << j) - 1)

    return b"".join(A[x][0].to_bytes(8, "little") for x in range(4))


def to_checksum(address):
    body = address[2:].lower()
    digest = keccak256(body.encode()).hex()
    return "0x" + "".join(c.upper() if int(digest[i], 16) >= 8 else c for i, c in enumerate(body))


def check_address(address):
    if not address.startswith("0x"):
        return False, "Address 0x nu aarambikkanum."
    if len(address) != 42:
        return False, f"Length thappu. 42 characters irukkanum, ithu {len(address)}."
    body = address[2:]
    if any(c not in "0123456789abcdefABCDEF" for c in body):
        return False, "Thappaana character irukku."
    if int(body, 16) == 0:
        return False, "Zero address-ku anuppa koodadhu."
    if body == body.lower() or body == body.upper():
        return False, "Checksum illa. Wallet-la irundhu marubadi copy pannunga."
    if address != to_checksum(address):
        return False, "Checksum match aagala. Oru letter thappa irukkalaam!"
    return True, "Address format and checksum sari."


def main():
    print("=== SafeSend: Address Checker ===")
    address = input("Receiver address paste pannunga: ").strip()
    ok, message = check_address(address)

    if not ok:
        print("WARNING:", message)
        return

    print("OK:", message)
    print(f"Neenga sure ah? Start: {address[:8]}  End: {address[-6:]}")


main()