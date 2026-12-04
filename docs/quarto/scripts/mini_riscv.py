# Copyright (C) 2026 SGo-Go. All rights reserved.
"""A tiny RISC-V (RV32I subset) assembler and simulator for the hardware lecture.

The goal is to make one idea visible: a program is a list of 32-bit numbers stored in the same memory as data.
Only a small part of RV32I is supported, so the code can be read in a few minutes.
"""

import re
from typing import NamedTuple, Protocol

# An instruction-set decoder is clearest with one branch per instruction class.
# pylint: disable=too-many-return-statements,too-many-branches

WORD_MASK = 0xFFFFFFFF
MEMORY_SIZE = 64 * 1024
IMM12_MIN, IMM12_MAX = -(2**11), 2**11 - 1

ABI_NAMES: dict[str, int] = {
    "zero": 0, "ra": 1, "sp": 2, "gp": 3, "tp": 4, "t0": 5, "t1": 6, "t2": 7, "s0": 8, "fp": 8, "s1": 9,
    **{f"a{n}": 10 + n for n in range(8)},
    **{f"s{n}": 16 + n for n in range(2, 12)},
    **{f"t{n}": 25 + n for n in range(3, 7)},
}  # fmt: skip

OP, OP_IMM, LOAD, STORE, BRANCH = 0x33, 0x13, 0x03, 0x23, 0x63
LUI, AUIPC, JAL, JALR, SYSTEM = 0x37, 0x17, 0x6F, 0x67, 0x73

R_TYPE: dict[str, tuple[int, int]] = {
    "add": (0b0000000, 0b000), "sub": (0b0100000, 0b000), "sll": (0b0000000, 0b001), "slt": (0b0000000, 0b010),
    "xor": (0b0000000, 0b100), "srl": (0b0000000, 0b101), "or": (0b0000000, 0b110), "and": (0b0000000, 0b111),
}  # fmt: skip
I_ARITHMETIC: dict[str, int] = {"addi": 0b000, "slti": 0b010, "xori": 0b100, "ori": 0b110, "andi": 0b111}
I_SHIFT: dict[str, int] = {"slli": 0b001, "srli": 0b101}
BRANCHES: dict[str, int] = {"beq": 0b000, "bne": 0b001, "blt": 0b100, "bge": 0b101}
I_TO_R = {"addi": "add", "slti": "slt", "xori": "xor", "ori": "or", "andi": "and", "slli": "sll", "srli": "srl"}


class _BinaryOperation(Protocol):
    def __call__(self, left: int, right: int) -> int:
        """Combine two 32-bit operands."""


def to_signed(value: int) -> int:
    """Interpret a 32-bit pattern as a two's-complement integer."""
    value &= WORD_MASK
    return value - 2**32 if value & 0x80000000 else value


def _sign_extend(value: int, bits: int) -> int:
    value &= (1 << bits) - 1
    return value - (1 << bits) if value & (1 << (bits - 1)) else value


ALU: dict[str, _BinaryOperation] = {
    "add": lambda left, right: left + right,
    "sub": lambda left, right: left - right,
    "and": lambda left, right: left & right,
    "or": lambda left, right: left | right,
    "xor": lambda left, right: left ^ right,
    "sll": lambda left, right: left << (right & 31),
    "srl": lambda left, right: left >> (right & 31),
    "slt": lambda left, right: int(to_signed(left) < to_signed(right)),
}


class Decoded(NamedTuple):
    """One decoded instruction with its register numbers and immediate value."""

    mnemonic: str
    rd: int = 0
    rs1: int = 0
    rs2: int = 0
    imm: int = 0


def decode(word: int) -> Decoded:
    """Split a 32-bit instruction word into an operation, registers and an immediate."""
    opcode, rd, funct3 = word & 0x7F, (word >> 7) & 0x1F, (word >> 12) & 0x7
    rs1, rs2, funct7 = (word >> 15) & 0x1F, (word >> 20) & 0x1F, word >> 25
    imm_i = _sign_extend(word >> 20, 12)
    if opcode == OP:
        for name, fields in R_TYPE.items():
            if fields == (funct7, funct3):
                return Decoded(name, rd, rs1, rs2)
    elif opcode == OP_IMM:
        for name, code in I_SHIFT.items():
            if code == funct3:
                return Decoded(name, rd, rs1, imm=rs2)
        for name, code in I_ARITHMETIC.items():
            if code == funct3:
                return Decoded(name, rd, rs1, imm=imm_i)
    elif opcode == LOAD and funct3 == 0b010:
        return Decoded("lw", rd, rs1, imm=imm_i)
    elif opcode == STORE and funct3 == 0b010:
        return Decoded("sw", rs1=rs1, rs2=rs2, imm=_sign_extend(((word >> 25) << 5) | ((word >> 7) & 0x1F), 12))
    elif opcode == BRANCH:
        imm = ((word >> 31) & 1) << 12 | ((word >> 7) & 1) << 11 | ((word >> 25) & 0x3F) << 5 | ((word >> 8) & 0xF) << 1
        for name, code in BRANCHES.items():
            if code == funct3:
                return Decoded(name, rs1=rs1, rs2=rs2, imm=_sign_extend(imm, 13))
    elif opcode in (LUI, AUIPC):
        return Decoded("lui" if opcode == LUI else "auipc", rd, imm=word >> 12)
    elif opcode == JAL:
        imm = (
            ((word >> 31) & 1) << 20
            | ((word >> 12) & 0xFF) << 12
            | ((word >> 20) & 1) << 11
            | ((word >> 21) & 0x3FF) << 1
        )
        return Decoded("jal", rd, imm=_sign_extend(imm, 21))
    elif opcode == JALR and funct3 == 0:
        return Decoded("jalr", rd, rs1, imm=imm_i)
    elif opcode == SYSTEM and word in (0x00000073, 0x00100073):
        return Decoded("ecall" if word == 0x00000073 else "ebreak")
    msg = f"unsupported instruction word 0x{word:08x}"
    raise ValueError(msg)


def disassemble(word: int) -> str:
    """Return assembly text for an instruction word."""
    ins = decode(word)
    name = ins.mnemonic
    if name in R_TYPE:
        return f"{name} x{ins.rd}, x{ins.rs1}, x{ins.rs2}"
    if name in I_TO_R:
        return f"{name} x{ins.rd}, x{ins.rs1}, {ins.imm}"
    if name in ("lw", "jalr"):
        return f"{name} x{ins.rd}, {ins.imm}(x{ins.rs1})"
    if name == "sw":
        return f"sw x{ins.rs2}, {ins.imm}(x{ins.rs1})"
    if name in BRANCHES:
        return f"{name} x{ins.rs1}, x{ins.rs2}, {ins.imm}"
    if name in ("lui", "auipc"):
        return f"{name} x{ins.rd}, 0x{ins.imm:x}"
    if name == "jal":
        return f"jal x{ins.rd}, {ins.imm}"
    return name


class _Statement(NamedTuple):
    mnemonic: str
    operands: list[str]
    address: int


_LABEL = re.compile(r"^\s*([A-Za-z_.][\w.]*):\s*(.*)$")
_MEMORY_OPERAND = re.compile(r"^(.+)\((\w+)\)$")


def _register(text: str) -> int:
    name = text.strip().lower()
    if match := re.fullmatch(r"x(\d+)", name):
        number = int(match.group(1))
        if number < 32:
            return number
    if name in ABI_NAMES:
        return ABI_NAMES[name]
    msg = f"unknown register {text!r}"
    raise ValueError(msg)


def _immediate(text: str) -> int:
    try:
        return int(text.strip(), 0)
    except ValueError:
        msg = f"bad immediate {text!r}"
        raise ValueError(msg) from None


def _imm12(value: int) -> int:
    if not IMM12_MIN <= value <= IMM12_MAX:
        msg = f"immediate {value} does not fit in a signed 12-bit field"
        raise ValueError(msg)
    return value


def _li_size(operand: str) -> int:
    return 1 if IMM12_MIN <= to_signed(_immediate(operand)) <= IMM12_MAX else 2


def _parse(source: str) -> tuple[list[_Statement], dict[str, int]]:
    statements: list[_Statement] = []
    labels: dict[str, int] = {}
    address = 0
    for raw_line in source.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        while match := _LABEL.match(line):
            if match.group(1) in labels:
                msg = f"duplicate label {match.group(1)!r}"
                raise ValueError(msg)
            labels[match.group(1)] = address
            line = match.group(2).strip()
        if not line:
            continue
        mnemonic, _, rest = line.partition(" ")
        operands = [part.strip() for part in rest.split(",")] if rest.strip() else []
        statements.append(_Statement(mnemonic.lower(), operands, address))
        address += 4 * (_li_size(operands[1]) if mnemonic.lower() == "li" else 1)
    return statements, labels


def _r_word(funct7: int, rs2: int, rs1: int, funct3: int, rd: int, opcode: int) -> int:
    return (funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode


def _i_word(imm: int, rs1: int, funct3: int, rd: int, opcode: int) -> int:
    return ((imm & 0xFFF) << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode


def _s_word(imm: int, rs2: int, rs1: int, funct3: int) -> int:
    imm &= 0xFFF
    return ((imm >> 5) << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | ((imm & 0x1F) << 7) | STORE


def _b_word(offset: int, rs2: int, rs1: int, funct3: int) -> int:
    if offset % 2 or not -(2**12) <= offset < 2**12:
        msg = f"branch offset {offset} is out of range"
        raise ValueError(msg)
    imm = offset & 0x1FFF
    return (
        ((imm >> 12) << 31)
        | (((imm >> 5) & 0x3F) << 25)
        | (rs2 << 20)
        | (rs1 << 15)
        | (funct3 << 12)
        | (((imm >> 1) & 0xF) << 8)
        | (((imm >> 11) & 1) << 7)
        | BRANCH
    )


def _j_word(offset: int, rd: int) -> int:
    if offset % 2 or not -(2**20) <= offset < 2**20:
        msg = f"jump offset {offset} is out of range"
        raise ValueError(msg)
    imm = offset & 0x1FFFFF
    return (
        ((imm >> 20) << 31)
        | (((imm >> 1) & 0x3FF) << 21)
        | (((imm >> 11) & 1) << 20)
        | (((imm >> 12) & 0xFF) << 12)
        | (rd << 7)
        | JAL
    )


def _target(text: str, labels: dict[str, int], address: int) -> int:
    return labels[text] - address if text in labels else _immediate(text)


def _memory_operand(text: str) -> tuple[int, int]:
    if not (match := _MEMORY_OPERAND.match(text)):
        msg = f"expected offset(register), got {text!r}"
        raise ValueError(msg)
    return _imm12(_immediate(match.group(1))), _register(match.group(2))


def _encode(statement: _Statement, labels: dict[str, int]) -> list[int]:
    name, ops, address = statement
    if name == "nop":
        return [_i_word(0, 0, 0, 0, OP_IMM)]
    if name == "ebreak":
        return [0x00100073]
    if name == "ecall":
        return [0x00000073]
    if name == "ret":
        return [_i_word(0, 1, 0, 0, JALR)]
    if name == "mv":
        return [_i_word(0, _register(ops[1]), 0, _register(ops[0]), OP_IMM)]
    if name == "li":
        return _encode_li(_register(ops[0]), to_signed(_immediate(ops[1])))
    if name == "j":
        return [_j_word(_target(ops[0], labels, address), 0)]
    if name in ("beqz", "bnez"):
        code = BRANCHES["beq" if name == "beqz" else "bne"]
        return [_b_word(_target(ops[1], labels, address), 0, _register(ops[0]), code)]
    if name in R_TYPE:
        funct7, funct3 = R_TYPE[name]
        return [_r_word(funct7, _register(ops[2]), _register(ops[1]), funct3, _register(ops[0]), OP)]
    if name in I_ARITHMETIC:
        imm = _imm12(_immediate(ops[2]))
        return [_i_word(imm, _register(ops[1]), I_ARITHMETIC[name], _register(ops[0]), OP_IMM)]
    if name in I_SHIFT:
        shamt = _immediate(ops[2])
        if not 0 <= shamt < 32:
            msg = f"shift amount {shamt} is out of range 0..31"
            raise ValueError(msg)
        return [_i_word(shamt, _register(ops[1]), I_SHIFT[name], _register(ops[0]), OP_IMM)]
    if name in ("lw", "jalr"):
        imm, base = _memory_operand(ops[1])
        return [_i_word(imm, base, 0b010 if name == "lw" else 0, _register(ops[0]), LOAD if name == "lw" else JALR)]
    if name == "sw":
        imm, base = _memory_operand(ops[1])
        return [_s_word(imm, _register(ops[0]), base, 0b010)]
    if name in BRANCHES:
        offset = _target(ops[2], labels, address)
        return [_b_word(offset, _register(ops[1]), _register(ops[0]), BRANCHES[name])]
    if name in ("lui", "auipc"):
        imm = _immediate(ops[1])
        if not 0 <= imm < 2**20:
            msg = f"upper immediate {imm} does not fit in 20 bits"
            raise ValueError(msg)
        return [(imm << 12) | (_register(ops[0]) << 7) | (LUI if name == "lui" else AUIPC)]
    if name == "jal":
        return [_j_word(_target(ops[1], labels, address), _register(ops[0]))]
    msg = f"unknown mnemonic {name!r}"
    raise ValueError(msg)


def _encode_li(rd: int, value: int) -> list[int]:
    if IMM12_MIN <= value <= IMM12_MAX:
        return [_i_word(value, 0, 0, rd, OP_IMM)]
    low = _sign_extend(value, 12)
    high = ((value - low) >> 12) & 0xFFFFF
    return [(high << 12) | (rd << 7) | LUI, _i_word(low, rd, 0, rd, OP_IMM)]


def assemble(source: str) -> list[int]:
    """Translate assembly text to a list of 32-bit instruction words (two passes: labels, then encoding)."""
    statements, labels = _parse(source)
    words: list[int] = []
    for statement in statements:
        words.extend(_encode(statement, labels))
    return words


def listing(words: list[int], address: int = 0) -> str:
    """Show addresses, machine words and the matching assembly side by side."""
    return "\n".join(
        f"0x{address + 4 * index:04x}:  0x{word:08x}  {disassemble(word)}" for index, word in enumerate(words)
    )


class TraceEntry(NamedTuple):
    """One executed instruction and the register it changed, if any."""

    pc: int
    word: int
    text: str
    register: int | None
    value: int | None


class Machine:
    """A single-core machine with 32 registers and one byte-addressed memory for code and data."""

    def __init__(self, memory_size: int = MEMORY_SIZE) -> None:
        """Create a machine with zeroed registers and memory."""
        self.memory = bytearray(memory_size)
        self.registers = [0] * 32
        self.pc = 0
        self.halted = False
        self.trace: list[TraceEntry] = []

    def load(self, words: list[int], address: int = 0) -> None:
        """Store instruction words in memory and point the program counter at them."""
        for index, word in enumerate(words):
            self.write_word(address + 4 * index, word)
        self.pc = address

    def _check(self, address: int) -> None:
        if address % 4 or not 0 <= address <= len(self.memory) - 4:
            msg = f"bad word address 0x{address:x}"
            raise IndexError(msg)

    def read_word(self, address: int) -> int:
        """Read a little-endian 32-bit word."""
        self._check(address)
        return int.from_bytes(self.memory[address : address + 4], "little")

    def write_word(self, address: int, value: int) -> None:
        """Write a little-endian 32-bit word."""
        self._check(address)
        self.memory[address : address + 4] = (value & WORD_MASK).to_bytes(4, "little")

    def step(self) -> None:
        """Fetch, decode and execute one instruction."""
        word = self.read_word(self.pc)
        ins = decode(word)
        regs = self.registers
        next_pc = self.pc + 4
        written: int | None = None
        value = 0
        name = ins.mnemonic
        if name in R_TYPE:
            written, value = ins.rd, ALU[name](regs[ins.rs1], regs[ins.rs2])
        elif name in I_TO_R:
            written, value = ins.rd, ALU[I_TO_R[name]](regs[ins.rs1], ins.imm & WORD_MASK)
        elif name == "lw":
            written, value = ins.rd, self.read_word((regs[ins.rs1] + ins.imm) & WORD_MASK)
        elif name == "sw":
            self.write_word((regs[ins.rs1] + ins.imm) & WORD_MASK, regs[ins.rs2])
        elif name in BRANCHES:
            left, right = regs[ins.rs1], regs[ins.rs2]
            taken = {
                "beq": left == right,
                "bne": left != right,
                "blt": to_signed(left) < to_signed(right),
                "bge": to_signed(left) >= to_signed(right),
            }[name]
            if taken:
                next_pc = self.pc + ins.imm
        elif name == "lui":
            written, value = ins.rd, ins.imm << 12
        elif name == "auipc":
            written, value = ins.rd, self.pc + (ins.imm << 12)
        elif name == "jal":
            written, value, next_pc = ins.rd, self.pc + 4, self.pc + ins.imm
        elif name == "jalr":
            written, value, next_pc = ins.rd, self.pc + 4, (regs[ins.rs1] + ins.imm) & ~1
        else:
            self.halted = True
        recorded: int | None = None
        if written:
            regs[written] = value & WORD_MASK
            recorded = written
        self.trace.append(
            TraceEntry(self.pc, word, disassemble(word), recorded, None if recorded is None else regs[recorded])
        )
        self.pc = next_pc & WORD_MASK if not self.halted else self.pc

    def run(self, max_steps: int = 10_000) -> int:
        """Run until `ebreak` and return the number of executed instructions."""
        steps = 0
        while not self.halted:
            if steps >= max_steps:
                msg = f"step limit of {max_steps} reached"
                raise RuntimeError(msg)
            self.step()
            steps += 1
        return steps
