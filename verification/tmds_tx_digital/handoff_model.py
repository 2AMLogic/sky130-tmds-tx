"""Reference model for the four-lane half-rate handoff of ``rtl/tmds_tx_digital.v``.

Written from the top's documented interface contract (the header comment of
``rtl/tmds_tx_digital.v`` and ``rtl/README.md``), not from its structure, so
a wiring mistake in the top cannot be reproduced identically here. It knows
only what that contract states:

  * every data lane is a ``tmds_encoder``: a four-stage pipeline whose reset
    value, and whose output while the pipeline flushes after reset, is the
    C1=0/C0=0 control character, and whose running disparity restarts at
    zero after reset or after any blanking symbol;
  * the character on a lane during pixel period ``j`` leaves on that lane's
    ``ser`` as five successive 2-bit words, ``ser[0]`` carrying the
    lower-indexed bit, the first of them five bit periods after the
    ``clk_pix`` edge that opens pixel period ``j`` -- given the documented
    reset release, one bit period or less after a ``clk_pix`` rising edge;
  * a half-rate pair register just out of reset emits ``00``, and the first
    character is loaded three half-rate cycles after the release edge, so
    exactly two ``00`` pairs precede the first character;
  * the final 2:1 multiplexer (built elsewhere; modelled here, not built)
    emits ``ser[0]`` on the high half of ``clk_half`` and ``ser[1]`` on the
    low half, so a pair ``(ser[0], ser[1])`` reaches the wire as two bits in
    that order;
  * the clock lane forwards the fixed TMDS clock character ``1111100000``.

Times are expressed as integers in whatever unit the caller's ``t_bit`` is
in (the bench uses 100 fs), so every instant in the contract is exact.

The per-lane encoding itself comes from ``tmds_model`` (the encoder bench's
independent golden model) and the character-to-pairs split from
``serializer_model`` (the serializer bench's), so this module adds only the
handoff timing and the lane structure.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

_VERIFICATION = Path(__file__).resolve().parent.parent
for _sibling in ("tmds_encoder", "tmds_serializer"):
    if str(_VERIFICATION / _sibling) not in sys.path:
        sys.path.insert(0, str(_VERIFICATION / _sibling))

import serializer_model  # noqa: E402
import tmds_model  # noqa: E402

Pair = tuple[int, int]
Symbol = tuple[int, int, int]  # (de, ctrl, data) sampled at one clk_pix edge

#: The character the clock lane forwards. Transmitted LSB first it is five 0s
#: then five 1s: one pixel-clock period at 50 % duty, which is what a DVI
#: receiver's clock lane is expected to carry.
CLOCK_CHARACTER = 0b1111100000

#: What a data lane's encoder outputs while in reset and while its pipeline
#: flushes after reset (``de`` = 0, ``ctrl`` = 0 at every stage).
CONTROL_00 = tmds_model.CONTROL_CODES[0b00]

#: Pixel periods after a reset release whose character is ``CONTROL_00``:
#: the output register's reset value in period 0, then the three remaining
#: stages of the four-stage pipeline flushing in periods 1 to 3. The first
#: symbol sampled after release (at the edge that opens period 1) appears in
#: period 4.
FLUSH_FRAMES = 4

#: All-zero pairs emitted between the reset release and the first character.
STARTUP_PAIRS = 2

#: Pairs each character is sent as.
PAIRS_PER_FRAME = 5

#: Bit periods per pixel period.
BITS_PER_FRAME = 10

#: Offset, in bit periods from the ``clk_pix`` edge that opens a pixel
#: period, at which the character's first pair appears on ``ser``.
FIRST_PAIR_OFFSET = 5


def pairs_of(word: int) -> list[Pair]:
    """One 10-bit character as its five ``(ser[0], ser[1])`` pairs, LSB first."""
    return serializer_model.char_to_ser_words(word)


def word_of(pairs: Sequence[Pair]) -> int:
    """Reassemble a 10-bit character from its five ordered pairs."""
    if len(pairs) != PAIRS_PER_FRAME:
        raise ValueError(f"a character is {PAIRS_PER_FRAME} pairs, got {len(pairs)}")
    word = 0
    for k, (lo, hi) in enumerate(pairs):
        word |= (lo & 1) << (2 * k)
        word |= (hi & 1) << (2 * k + 1)
    return word


def serial_bits(pairs: Sequence[Pair]) -> list[int]:
    """The bit sequence a final 2:1 multiplexer puts on the wire.

    ``ser[0]`` is emitted on the high half of ``clk_half`` and ``ser[1]`` on
    the low half, so each pair becomes two consecutive bits, ``ser[0]`` first.
    """
    return serializer_model.ser_words_to_bitstream(list(pairs))


def pair_start(frame: int, k: int, t_bit: int) -> int:
    """Time, in units of ``t_bit`` relative to the clk_pix edge R0 of the
    release, at which pair ``k`` (0..4) of ``frame`` appears on ``ser``."""
    return (BITS_PER_FRAME * frame + FIRST_PAIR_OFFSET + 2 * k) * t_bit


def bit_start(frame: int, b: int, t_bit: int) -> int:
    """Time at which bit ``b`` (LSB first, 0..9) of ``frame`` starts on the wire."""
    return (BITS_PER_FRAME * frame + FIRST_PAIR_OFFSET + b) * t_bit


class DataLane:
    """Expected character stream of one data lane."""

    def characters(self, symbols: Sequence[Symbol]) -> list[int]:
        """Characters for the frames that follow a reset release.

        ``symbols[i]`` is the symbol sampled at the ``i``-th ``clk_pix``
        rising edge after the release edge; it appears in frame ``i + 4``.
        """
        out = [CONTROL_00] * FLUSH_FRAMES
        disparity = 0
        for de, ctrl, data in symbols:
            if de:
                code, disparity = tmds_model.encode(data, disparity)
            else:
                code, disparity = tmds_model.encode_control(ctrl), 0
            out.append(code)
        return out


def clock_lane_characters(n_frames: int) -> list[int]:
    """The clock lane forwards the same character in every frame."""
    return [CLOCK_CHARACTER] * n_frames


def pairs_for(characters: Sequence[int]) -> list[Pair]:
    """The pairs a lane emits for ``characters`` after a reset release,
    including the two start-up pairs that precede the first character."""
    out: list[Pair] = [(0, 0)] * STARTUP_PAIRS
    for word in characters:
        out.extend(pairs_of(word))
    return out


def serial_for(characters: Sequence[int]) -> list[int]:
    """The wire-order bit stream for ``characters`` after a reset release."""
    return serial_bits(pairs_for(characters))
