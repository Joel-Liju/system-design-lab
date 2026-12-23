import string

# 62 characters, in this order: 0-9, A-Z, a-z.
ALPHABET = string.digits + string.ascii_uppercase + string.ascii_lowercase


def encode(n: int) -> str:
    """Encode a non-negative integer as a base62 string.
    Contract:
      - encode(0) == "0"
      - most significant digit first (encode(62) == "10")
      - raises ValueError if n < 0
    """
    if n < 0:
      raise ValueError("n must be non-negative")

    if n == 0:
        return ALPHABET[0]

    base = len(ALPHABET)
    encodedString = ""
    while n > 0:
        n, remainder = divmod(n, base)
        encodedString = ALPHABET[remainder] + encodedString
    return encodedString


def decode(s: str) -> int:
    """Inverse of encode.
    Contract:
      - decode(encode(n)) == n for every n >= 0
      - raises ValueError if s is empty or contains a character outside ALPHABET
    """
    if not s:
      raise ValueError("s must be non-empty")
    
    decodedValue = 0
    base = len(ALPHABET)
    while s:
      if s[0] not in ALPHABET:
        raise ValueError("s contains a character outside ALPHABET")
      val = ALPHABET.index(s[0])
      decodedValue = decodedValue * base + val
      s = s[1:]
    return decodedValue


class CodeGenerator:
    """Hands out short codes that are unique for the lifetime of the object.
    Strategy is YOUR choice (counter + base62, random + collision check, or
    something else). Write your choice and the reason in DESIGN.md.
    Contract:
      - next_code() returns a non-empty str made only of ALPHABET characters
      - no two calls ever return the same code
    """

    def __init__(self) -> None:
        self.counter = 0

    def next_code(self) -> str:
        """Return a new short code not already handed out. 
        Contract: non-empty, URL-safe, unique among codes handed out by this object.
        """
        code = encode(self.counter)
        self.counter += 1
        return code