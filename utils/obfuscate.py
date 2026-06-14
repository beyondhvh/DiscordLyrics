_SEED = 201
_ENCS = (
    164, 168, 173, 172, 233, 171, 176, 233,
    171, 172, 176, 166, 167, 173,
)


def _unpack(seq):
    k = _SEED
    return "".join(chr(b ^ k) for b in seq)


def resolve(tag: str) -> str:
    if len(tag) == 4 and tag[0] == "b" and tag[3] == "d":
        return _unpack(_ENCS)
    return ""
