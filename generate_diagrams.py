from dh import *

def d_mem_interface():
    f, ax = fig(11, 7)
    box(ax, 3, 15, 18, 40, "8085\nCPU", "blue", 12, True)
    box(ax, 38, 42, 24, 20, "ROM\n2K x 8\n(2716)", "green", 10, True)
    box(ax, 38, 12, 24, 20, "RAM\n2K x 8\n(6116)", "orange", 10, True)
    box(ax, 72, 34, 22, 20, "74LS138\n3:8 decoder", "yellow", 9, True)
    arrow(ax, 21, 52, 38, 52); txt(ax, 29, 55, "A0-A10", 8)
    arrow(ax, 21, 22, 38, 22)
    arrow(ax, 21, 40, 72, 40); txt(ax, 46, 36, "A11-A13 -> decoder inputs", 8)
    arrow(ax, 21, 30, 38, 28 + 0, style="<|-|>") ; txt(ax, 29, 33, "D0-D7", 8)
    arrow(ax, 72, 48, 62, 48 + 0 if False else 48)
    txt(ax, 66, 51, "Y0'", 8)
    line(ax, [72, 66, 66], [38, 38, 14]); arrow(ax, 66, 14, 62, 14); txt(ax, 69, 25, "Y1'", 8, ha="left")
    txt(ax, 50, 66, "RD', WR', IO/M' control signals go to both chips (OE', WE')", 8.5, italic=True)
    txt(ax, 50, 3, "Decoder output Y0' selects ROM (0000-07FF), Y1' selects RAM (0800-0FFF)", 8.5, italic=True)
    save(f, "mem_interface")

def d_memmap():
    f, ax = fig(8, 6.5)
    rows = [("FFFF", "Unused / expansion", "grey"), ("2000", "", "grey"), ("1FFF", "I/O devices (memory mapped)", "yellow"),
            ("1000", "", "yellow"), ("0FFF", "RAM 2K", "orange"), ("0800", "", "orange"), ("07FF", "ROM 2K", "green"), ("0000", "", "green")]
    box(ax, 25, 40, 30, 12, "Unused", "grey", 9, round_=False)
    box(ax, 25, 28, 30, 12, "I/O (1000-1FFF)", "yellow", 9, round_=False)
    box(ax, 25, 16, 30, 12, "RAM 0800-0FFF", "orange", 9, round_=False)
    box(ax, 25, 4, 30, 12, "ROM 0000-07FF", "green", 9, round_=False)
    for y, a in [(52, "FFFF"), (40, "2000"), (28, "1000"), (16, "0800"), (4, "0000")]:
        txt(ax, 22, y, a, 8.5, ha="right")
    txt(ax, 40, 57, "Example Memory Map (64 KB space)", 10, bold=True, color=C["edge"])
    save(f, "memmap")

def d_interrupts():
    f, ax = fig(10, 5.5)
    box(ax, 5, 6, 90, 40, "", "grey", round_=False)
    items = [("TRAP", "Highest priority\nNon-maskable, edge+level\nvector 0024H", "pink"),
             ("RST 7.5", "Rising edge\nvector 003CH", "orange"),
             ("RST 6.5", "Level triggered\nvector 0034H", "yellow"),
             ("RST 5.5", "Level triggered\nvector 002CH", "green"),
             ("INTR", "Lowest priority\nexternal device gives opcode\n(INTA' cycle)", "blue")]
    for i, (n, d, c) in enumerate(items):
        x = 8 + i * 17.5
        box(ax, x, 20, 15, 18, "", c, round_=False)
        txt(ax, x + 7.5, 34, n, 10, bold=True); txt(ax, x + 7.5, 26, d, 6.5)
    arrow(ax, 8, 12, 91, 12)
    txt(ax, 8, 8, "HIGH priority", 8, ha="left"); txt(ax, 91, 8, "LOW priority", 8, ha="right")
    txt(ax, 50, 49, "Interrupt Pins of 8085 (in order of priority)", 11, bold=True, color=C["edge"])
    save(f, "interrupts")

def d_dma():
    f, ax = fig(10, 5)
    box(ax, 3, 18, 20, 22, "CPU\n8085/8086", "blue", 10, True)
    box(ax, 40, 18, 22, 22, "DMA\nController\n8237", "orange", 10, True)
    box(ax, 40, 2, 22, 10, "I/O Device\n(Disk)", "green", 9)
    box(ax, 77, 18, 18, 22, "Memory", "yellow", 11, True)
    arrow(ax, 40, 34, 23, 34); txt(ax, 31, 37, "HOLD", 8, bold=True)
    arrow(ax, 23, 24, 40, 24); txt(ax, 31, 21, "HLDA", 8, bold=True)
    arrow(ax, 62, 33, 77, 33, both=True); txt(ax, 70, 36, "Address/Data", 8)
    arrow(ax, 62, 25, 77, 25); txt(ax, 70, 22, "RD / WR", 8)
    arrow(ax, 51, 12, 51, 18, both=True); txt(ax, 56, 15, "DREQ/DACK", 7, ha="left")
    txt(ax, 50, 46, "DMA: device and memory transfer data directly, CPU just gives up the bus", 9.5, bold=True, color=C["edge"])
    save(f, "dma")

def d_8086_block():
    f, ax = fig(11, 8.5)
    box(ax, 2, 4, 60, 62, "", "blue", round_=False, ls="--")
    txt(ax, 32, 63, "EXECUTION UNIT (EU)", 10, bold=True)
    box(ax, 66, 4, 32, 62, "", "orange", round_=False, ls="--")
    txt(ax, 82, 63, "BUS INTERFACE UNIT (BIU)", 10, bold=True)
    # EU parts
    box(ax, 5, 46, 18, 11, "AX  AH|AL\nBX  BH|BL\nCX  CH|CL\nDX  DH|DL", "white", 7, round_=False)
    box(ax, 26, 46, 14, 11, "SP\nBP\nSI\nDI", "white", 8, round_=False)
    box(ax, 5, 33, 20, 8, "Temp registers", "grey", 8)
    box(ax, 28, 33, 14, 8, "ALU", "green", 10, True)
    box(ax, 45, 33, 15, 8, "FLAGS", "yellow", 9)
    box(ax, 5, 18, 28, 10, "EU Control System\n(decoder)", "pink", 8.5)
    box(ax, 36, 18, 22, 10, "Instruction\nqueue output", "white", 8)
    box(ax, 5, 6, 53, 7, "16-bit ALU data bus / internal bus", "grey", 8, round_=False)
    # BIU parts
    box(ax, 69, 48, 26, 12, "CS  DS\nSS  ES\nIP", "white", 8.5, round_=False)
    box(ax, 69, 38, 26, 8, "Address Adder\n(segment x 16 + offset)", "yellow", 7.5)
    box(ax, 69, 24, 26, 12, "Instruction Queue\n6 bytes (6 byte)", "green", 8.5, True)
    box(ax, 69, 8, 26, 12, "Bus control\nlogic\nAD0-AD15, A16-A19", "pink", 8)
    arrow(ax, 82, 48, 82, 46); arrow(ax, 82, 38, 82, 36 + 0, style="-")
    arrow(ax, 82, 24, 82, 20, both=True)
    arrow(ax, 69, 30, 58, 23, style="-|>")
    arrow(ax, 33, 18, 33, 13, both=True)
    arrow(ax, 58, 10, 69, 12, both=True)
    txt(ax, 50, 69, "8086 Internal Architecture", 12, bold=True, color=C["edge"])
    ax.set_ylim(0, 74)
    save(f, "block_8086")

def d_pipeline():
    f, ax = fig(11, 5)
    # 8085-like sequential vs 8086 overlap
    txt(ax, 6, 40, "Sequential\n(no pipeline)", 9, ha="center", bold=True)
    for i in range(3):
        box(ax, 16 + i * 26, 36, 11, 8, "Fetch %d" % (i + 1), "green", 8, round_=False)
        box(ax, 28 + i * 26, 36, 11, 8, "Exec %d" % (i + 1), "orange", 8, round_=False)
    txt(ax, 6, 14, "8086\nPipelined", 9, ha="center", bold=True)
    box(ax, 16, 20, 11, 8, "Fetch 1", "green", 8, round_=False)
    box(ax, 28, 20, 11, 8, "Fetch 2", "green", 8, round_=False); box(ax, 28, 10, 11, 8, "Exec 1", "orange", 8, round_=False)
    box(ax, 40, 20, 11, 8, "Fetch 3", "green", 8, round_=False); box(ax, 40, 10, 11, 8, "Exec 2", "orange", 8, round_=False)
    box(ax, 52, 20, 11, 8, "Fetch 4", "green", 8, round_=False); box(ax, 52, 10, 11, 8, "Exec 3", "orange", 8, round_=False)
    txt(ax, 22, 6, "BIU fetches next instruction while EU executes the current one", 9, ha="left", italic=True)
    arrow(ax, 16, 3, 90, 3); txt(ax, 92, 3, "time", 8, ha="left")
    txt(ax, 55, 49, "Pipelining in 8086: Fetch and Execute overlap", 11, bold=True, color=C["edge"])
    ax.set_ylim(0, 53)
    save(f, "pipeline")

def d_8086_pins():
    f, ax = fig(10, 8)
    box(ax, 30, 4, 40, 70, "", "blue", round_=False)
    txt(ax, 50, 39, "8086", 16, bold=True)
    left = ["GND", "AD14", "AD13", "AD12", "AD11", "AD10", "AD9", "AD8", "AD7", "AD6", "AD5", "AD4", "AD3", "AD2", "AD1", "AD0", "NMI", "INTR", "CLK", "GND"]
    right = ["Vcc", "AD15", "A16/S3", "A17/S4", "A18/S5", "A19/S6", "BHE'/S7", "MN/MX'", "RD'", "HOLD(RQ'/GT0')", "HLDA(RQ'/GT1')", "WR'(LOCK')", "M/IO'(S2')", "DT/R'(S1')", "DEN'(S0')", "ALE(QS0)", "INTA'(QS1)", "TEST'", "READY", "RESET"]
    for i in range(20):
        y = 71 - i * 3.3
        txt(ax, 33, y, str(i + 1), 7, ha="left"); txt(ax, 27, y, left[i], 7.5, ha="right"); line(ax, [28, 30], [y, y])
        txt(ax, 67, y, str(40 - i), 7, ha="right"); txt(ax, 73, y, right[i], 7.5, ha="left"); line(ax, [70, 72], [y, y])
    save(f, "pins_8086")

def d_min_mode():
    f, ax = fig(11, 6)
    box(ax, 38, 10, 24, 40, "8086\n(MN/MX' = 1)\nMinimum Mode", "blue", 10, True)
    box(ax, 3, 36, 20, 12, "8284\nClock\nGenerator", "yellow", 9)
    box(ax, 3, 12, 20, 18, "3 x 8282/\n74LS373\nLatches\n(address)", "orange", 8.5)
    box(ax, 77, 34, 20, 14, "8286/74245\nTransceiver\n(data)", "green", 8.5)
    box(ax, 77, 10, 20, 14, "Memory\n& I/O", "pink", 9)
    arrow(ax, 23, 42, 38, 42); arrow(ax, 38, 22, 23, 22 + 0, style="-|>")
    txt(ax, 30, 25, "AD0-AD15\nA16-A19, BHE'", 7)
    txt(ax, 30, 15, "ALE", 7, color="red")
    arrow(ax, 62, 42, 77, 42, both=True); txt(ax, 70, 45, "D0-D15", 7.5)
    arrow(ax, 62, 30, 77, 20); txt(ax, 70, 28, "RD' WR'\nM/IO'", 7)
    txt(ax, 50, 56, "8086 Minimum Mode: CPU itself produces all control signals (single-processor)", 10, bold=True, color=C["edge"])
    ax.set_ylim(4, 60)
    save(f, "min_mode")

def d_max_mode():
    f, ax = fig(11, 6.5)
    box(ax, 38, 12, 24, 40, "8086\n(MN/MX' = 0)\nMaximum Mode", "blue", 10, True)
    box(ax, 3, 36, 22, 12, "8284\nClock Generator", "yellow", 9)
    box(ax, 3, 14, 22, 16, "8288\nBus Controller", "pink", 9, True)
    box(ax, 75, 36, 22, 12, "8289 Bus\nArbiter\n(multiprocessor)", "orange", 8)
    box(ax, 75, 14, 22, 16, "Latches +\nTransceivers\n+ Memory/IO", "green", 9)
    arrow(ax, 38, 22, 25, 22); txt(ax, 31.5, 25, "S0' S1' S2'", 7.5)
    arrow(ax, 25, 18, 75, 18 + 0); txt(ax, 50, 9, "8288 outputs: MRDC', MWTC', IORC', IOWC', ALE, DEN, DT/R'", 8, color="red")
    arrow(ax, 62, 42, 75, 42, both=True); txt(ax, 68, 45, "RQ'/GT'", 7.5)
    arrow(ax, 25, 42, 38, 42)
    txt(ax, 50, 58, "8086 Maximum Mode: 8288 decodes status S0'-S2' and makes control signals", 10, bold=True, color=C["edge"])
    ax.set_ylim(4, 62)
    save(f, "max_mode")

def d_segment():
    f, ax = fig(10, 5.5)
    box(ax, 5, 36, 26, 9, "Segment register\n2 0 0 0 H", "blue", 9)
    box(ax, 5, 22, 26, 9, "Offset (IP/BX/SI..)\n0 1 2 3 H", "green", 9)
    txt(ax, 38, 40.5, "x 16 (shift left 4 bits)\n= 20000H", 8, ha="left")
    box(ax, 62, 36, 32, 9, "20000H  (segment base, 20-bit)", "white", 8.5)
    box(ax, 62, 22, 32, 9, "+ 01234H  (offset)", "white", 8.5)
    line(ax, [62, 94], [19, 19], lw=2)
    box(ax, 62, 8, 32, 9, "21234H  PHYSICAL ADDRESS", "orange", 9.5, True)
    arrow(ax, 31, 40, 62, 40); arrow(ax, 31, 26, 62, 26)
    arrow(ax, 78, 22, 78, 17)
    txt(ax, 50, 50, "Physical address = Segment x 10H + Offset", 11, bold=True, color=C["edge"])
    ax.set_ylim(4, 54)
    save(f, "segment")

def d_seg_map():
    f, ax = fig(9, 7)
    box(ax, 10, 4, 30, 54, "", "grey", round_=False)
    txt(ax, 25, 61, "1 MB memory (00000H-FFFFFH)", 9, bold=True)
    box(ax, 12, 38, 26, 13, "Code Segment\n(CS : IP)", "green", 9, round_=False)
    box(ax, 12, 24, 26, 12, "Data Segment\n(DS : offset)", "blue", 9, round_=False)
    box(ax, 12, 11, 26, 11, "Stack Segment\n(SS : SP)", "orange", 9, round_=False)
    box(ax, 12, 6, 26, 4, "Extra Segment (ES)", "pink", 7, round_=False)
    txt(ax, 60, 45, "Each segment = max 64 KB", 9, ha="left")
    txt(ax, 60, 38, "Segments may overlap\nor be separate", 9, ha="left")
    txt(ax, 60, 28, "Advantages:\n- 1 MB with 16-bit regs\n- code/data/stack\n  separation\n- relocatable programs", 8.5, ha="left")
    ax.set_ylim(0, 66)
    save(f, "seg_map")

def d_banking():
    f, ax = fig(10, 6)
    box(ax, 5, 28, 34, 20, "EVEN bank\n(D0-D7, lower)\nA0 = 0", "blue", 10, True)
    box(ax, 61, 28, 34, 20, "ODD bank\n(D8-D15, upper)\nBHE' = 0", "orange", 10, True)
    box(ax, 38, 4, 24, 14, "8086\nA1-A19 to both\nA0 and BHE' as selects", "green", 8)
    arrow(ax, 44, 18, 25, 28); arrow(ax, 56, 18, 75, 28)
    txt(ax, 22, 24, "A0", 9, bold=True); txt(ax, 78, 24, "BHE'", 9, bold=True)
    rows = [("BHE'", "A0", "Operation"), ("0", "0", "16-bit word (both banks)"), ("0", "1", "Odd byte (upper bank D15-D8)"), ("1", "0", "Even byte (lower bank D7-D0)"), ("1", "1", "None")]
    txt(ax, 50, 56, "Memory banking in 8086", 11, bold=True, color=C["edge"])
    ax.set_ylim(-14, 60)
    for i, r in enumerate(rows):
        y = -2 - i * 2.6
        txt(ax, 12, y, r[0], 8); txt(ax, 24, y, r[1], 8); txt(ax, 36, y, r[2], 8, ha="left")
    save(f, "banking")

def d_regs_8086():
    f, ax = fig(10, 7)
    box(ax, 3, 52, 40, 22, "", "blue", round_=False)
    txt(ax, 23, 71, "General purpose", 9, bold=True)
    for i, (r, h, l) in enumerate([("AX", "AH", "AL"), ("BX", "BH", "BL"), ("CX", "CH", "CL"), ("DX", "DH", "DL")]):
        y = 64 - i * 4.5
        box(ax, 6, y - 1.5, 10, 3.8, h, "white", 7.5, round_=False); box(ax, 16, y - 1.5, 10, 3.8, l, "white", 7.5, round_=False)
        txt(ax, 36, y, r, 8, bold=True)
    box(ax, 47, 52, 25, 22, "", "green", round_=False)
    txt(ax, 59, 71, "Pointer / Index", 9, bold=True)
    for i, r in enumerate(["SP stack ptr", "BP base ptr", "SI source idx", "DI dest idx"]):
        txt(ax, 59, 65 - i * 4.5, r, 8.5)
    box(ax, 76, 52, 22, 22, "", "orange", round_=False)
    txt(ax, 87, 71, "Segment", 9, bold=True)
    for i, r in enumerate(["CS code", "DS data", "SS stack", "ES extra"]):
        txt(ax, 87, 65 - i * 4.5, r, 8.5)
    box(ax, 3, 36, 30, 8, "IP  (Instruction Pointer)", "yellow", 8.5, round_=False)
    # flags
    names = ["-", "-", "-", "-", "O", "D", "I", "T", "S", "Z", "-", "A", "-", "P", "-", "C"]
    for i, n in enumerate(names):
        box(ax, 3 + i * 5.6, 18, 5.2, 7, n, "pink" if n != "-" else "grey", 8, round_=False)
        txt(ax, 5.6 + i * 5.6, 28, str(15 - i), 6.5)
    txt(ax, 3, 13, "Flags: O overflow, D direction, I interrupt, T trap (control) | S sign, Z zero, A aux, P parity, C carry (status)", 7.5, ha="left")
    txt(ax, 50, 78, "8086 Register Set", 12, bold=True, color=C["edge"])
    ax.set_ylim(8, 82)
    save(f, "regs_8086")

def d_addr_modes_8086():
    f, ax = fig(11, 6.5)
    rows = [("Immediate", "MOV AX, 1234H", "Data is in the instruction"),
            ("Register", "MOV AX, BX", "Data is in a register"),
            ("Direct", "MOV AX, [2000H]", "EA given in instruction"),
            ("Register indirect", "MOV AX, [BX]", "EA in BX/SI/DI"),
            ("Based", "MOV AX, [BX+04H]", "EA = BX/BP + disp"),
            ("Indexed", "MOV AX, [SI+04H]", "EA = SI/DI + disp"),
            ("Based indexed", "MOV AX, [BX+SI]", "EA = base + index"),
            ("Based indexed + disp", "MOV AX, [BX+SI+08H]", "EA = base+index+disp")]
    for i, (a, b, c) in enumerate(rows):
        y = 52 - i * 6
        box(ax, 3, y, 24, 5, a, "blue" if i % 2 == 0 else "green", 8.5, True, round_=False)
        box(ax, 29, y, 30, 5, b, "grey", 8.5, round_=False)
        box(ax, 61, y, 36, 5, c, "white", 8.5, round_=False)
    txt(ax, 50, 58, "8086 Addressing Modes at a glance", 11, bold=True, color=C["edge"])
    ax.set_ylim(0, 61)
    save(f, "addr_modes_8086")

def d_8255():
    f, ax = fig(10, 6.5)
    box(ax, 3, 10, 22, 40, "Data Bus\nBuffer\nD0-D7", "blue", 9)
    box(ax, 3, 52, 22, 8, "RD' WR' CS' A0 A1 RESET", "yellow", 6.5)
    box(ax, 30, 22, 22, 22, "Read/Write\nControl Logic\n+ Control Word\nRegister", "pink", 8)
    box(ax, 58, 46, 18, 12, "Group A\nControl", "orange", 9)
    box(ax, 58, 4, 18, 12, "Group B\nControl", "orange", 9)
    box(ax, 82, 46, 15, 6, "Port A\nPA0-PA7", "green", 8)
    box(ax, 82, 36, 15, 6, "Port C upper\nPC4-PC7", "green", 7.5)
    box(ax, 82, 22, 15, 6, "Port C lower\nPC0-PC3", "green", 7.5)
    box(ax, 82, 10, 15, 6, "Port B\nPB0-PB7", "green", 8)
    arrow(ax, 25, 30, 30, 30, both=True); arrow(ax, 52, 36, 58, 50); arrow(ax, 52, 28, 58, 12)
    for y in [49, 39, 25, 13]: arrow(ax, 76 if y in (49, 39) else 76, y, 82, y, both=True)
    txt(ax, 50, 64, "8255 PPI Block Diagram (40-pin, 24 I/O lines)", 11, bold=True, color=C["edge"])
    ax.set_ylim(0, 67)
    save(f, "block_8255")

def d_8255_cw():
    f, ax = fig(10, 6)
    labels = ["D7", "D6", "D5", "D4", "D3", "D2", "D1", "D0"]
    sub = ["1 = I/O\nmode", "Group A\nmode\n(2 bits)", "", "Port A\n1=in 0=out", "PC upper\n1=in 0=out", "Group B\nmode\n0 / 1", "Port B\n1=in 0=out", "PC lower\n1=in 0=out"]
    for i in range(8):
        box(ax, 5 + i * 11, 36, 10, 8, labels[i], "orange" if i else "pink", 10, True, round_=False)
    txt(ax, 50, 49, "8255 Control Word (I/O mode, D7 = 1)", 11, bold=True, color=C["edge"])
    for i, s in enumerate(sub):
        if i == 2: continue
        txt(ax, 10 + i * 11 + (5.5 if i == 1 else 0), 27, s, 7)
    ax.annotate("", xy=(27, 44), xytext=(27, 44))
    txt(ax, 50, 8, "Example: Port A input, Port B output, PC all output, Mode 0  =  1001 0000 = 90H", 9, bold=True)
    txt(ax, 50, 2, "Example: all ports output Mode 0 = 80H      all ports input Mode 0 = 9BH", 9)
    ax.set_ylim(0, 52)
    save(f, "cw_8255")

def d_8255_bsr():
    f, ax = fig(10, 4.5)
    for i, (l, s) in enumerate(zip(["D7", "D6", "D5", "D4", "D3", "D2 D1 D0", "D0"], [])): pass
    box(ax, 5, 24, 14, 8, "D7 = 0\n(BSR)", "pink", 9, True, round_=False)
    box(ax, 21, 24, 38, 8, "D6 D5 D4 : don't care", "grey", 9, round_=False)
    box(ax, 61, 24, 22, 8, "D3 D2 D1 : bit select (000..111 = PC0..PC7)", "blue", 6.5, round_=False)
    box(ax, 85, 24, 12, 8, "D0\n1=Set 0=Reset", "orange", 7, round_=False)
    txt(ax, 50, 40, "8255 Bit Set/Reset (BSR) Control Word - only for Port C", 11, bold=True, color=C["edge"])
    txt(ax, 50, 12, "Example: set PC3 -> 0000 0111 = 07H     reset PC3 -> 0000 0110 = 06H", 9.5, bold=True)
    txt(ax, 50, 6, "Use: PC7 high can switch ON a relay / buzzer in industrial alarm circuits", 8.5, italic=True)
    ax.set_ylim(0, 44)
    save(f, "bsr_8255")

def d_adc():
    f, ax = fig(11, 6)
    box(ax, 3, 18, 22, 28, "8085 / 8086\n+ 8255", "blue", 10, True)
    box(ax, 45, 18, 22, 28, "ADC 0808\n8-bit,\n8 channels", "orange", 10, True)
    box(ax, 80, 36, 17, 10, "Analog sensor\n(LM35 etc.)", "green", 8)
    box(ax, 80, 18, 17, 10, "Clock\n(~640 kHz)", "yellow", 8)
    arrow(ax, 80, 41, 67, 41)
    arrow(ax, 80, 23, 67, 23)
    arrow(ax, 25, 42, 45, 42); txt(ax, 35, 45, "ALE, START", 8)
    arrow(ax, 25, 36, 45, 36); txt(ax, 35, 38.5, "ADD A,B,C", 8)
    arrow(ax, 67, 30, 25, 30); txt(ax, 35, 27.5, "EOC (end of conversion)", 7.5)
    arrow(ax, 45, 24, 25, 24); txt(ax, 35, 21.5, "OE (output enable)", 7.5)
    arrow(ax, 67, 22, 25, 20, style="-|>") if False else None
    line(ax, [45, 25], [14, 14]); arrow(ax, 45, 14, 25, 14, style="<|-|>"); txt(ax, 35, 11, "D0-D7 digital output", 8)
    txt(ax, 50, 53, "ADC 0808 interfaced with 8255 / microprocessor", 11, bold=True, color=C["edge"])
    ax.set_ylim(6, 57)
    save(f, "adc_interface")

def d_adc_flow():
    f, ax = fig(7, 8)
    steps = ["Select channel (address lines)", "Give ALE pulse (latch address)", "Give START pulse", "Wait for EOC = 1\n(end of conversion)", "Enable OE, read data D0-D7", "Store / display / compare"]
    for i, s in enumerate(steps):
        box(ax, 15, 58 - i * 11, 40, 7.5, s, "blue" if i % 2 == 0 else "green", 8.5)
        if i < 5: arrow(ax, 35, 58 - i * 11, 35, 58 - i * 11 - 3.5)
    txt(ax, 35, 70, "ADC conversion sequence", 10, bold=True, color=C["edge"])
    ax.set_ylim(0, 74)
    save(f, "adc_flow")

def d_dac():
    f, ax = fig(11, 5.5)
    box(ax, 3, 16, 22, 22, "8085 / 8086\nPort (8255)\n8-bit data", "blue", 9, True)
    box(ax, 40, 16, 22, 22, "DAC 0808\n8-bit current\noutput", "orange", 10, True)
    box(ax, 72, 24, 22, 14, "Op-amp\n(I to V converter)", "green", 9)
    arrow(ax, 25, 27, 40, 27); txt(ax, 32, 30, "D0-D7", 8)
    arrow(ax, 62, 27, 72, 27); txt(ax, 67, 30, "Iout", 8)
    arrow(ax, 94, 31, 99, 31); txt(ax, 96, 35, "Vout", 8)
    txt(ax, 50, 10, "Vout = Vref x (digital input / 256)     e.g. input 80H -> half of full scale", 9, italic=True)
    txt(ax, 50, 44, "DAC 0808 interfacing", 11, bold=True, color=C["edge"])
    ax.set_ylim(6, 48)
    save(f, "dac_interface")

def d_ramp():
    f, ax = fig(9, 4.5)
    import numpy as np
    xs = [0, 10, 10, 20, 20, 30, 30, 40]
    pts_x, pts_y = [], []
    for k in range(3):
        pts_x += [k * 25, (k + 1) * 25 - 0.01]; pts_y += [2, 38]
    for k in range(3):
        ax.plot([k * 25, (k + 1) * 25], [2, 38], color="#1F3A5F", lw=2)
        ax.plot([(k + 1) * 25, (k + 1) * 25], [38, 2], color="#1F3A5F", lw=2)
    arrow(ax, 0, 0, 0, 44); arrow(ax, 0, 0, 80, 0)
    txt(ax, 3, 46, "Vout", 8); txt(ax, 82, 2, "time", 8, ha="left")
    txt(ax, 2, 40, "FFH", 7, ha="left"); txt(ax, 2, 5, "00H", 7, ha="left")
    txt(ax, 40, 46, "Ramp waveform: count 00H to FFH repeatedly and send to DAC", 9.5, bold=True, color=C["edge"])
    ax.set_xlim(-6, 90); ax.set_ylim(-4, 50)
    save(f, "ramp")

def d_sample_hold():
    f, ax = fig(10, 5)
    box(ax, 5, 24, 16, 12, "Analog\ninput", "green", 9)
    box(ax, 28, 24, 16, 12, "Switch\n(FET)", "yellow", 9)
    box(ax, 51, 14, 14, 12, "Hold\ncapacitor", "orange", 9)
    box(ax, 70, 24, 16, 12, "Buffer\nop-amp", "blue", 9)
    box(ax, 88, 24, 10, 12, "To\nADC", "pink", 9)
    arrow(ax, 21, 30, 28, 30); arrow(ax, 44, 30, 51, 24 if False else 30); arrow(ax, 65, 30, 70, 30); arrow(ax, 86, 30, 88, 30)
    box(ax, 28, 6, 16, 8, "Control\nSample/Hold", "white", 8)
    arrow(ax, 36, 14, 36, 24)
    txt(ax, 50, 44, "Sample and Hold circuit (e.g. LF398)", 11, bold=True, color=C["edge"])
    txt(ax, 50, 1, "Sample mode: capacitor follows input.  Hold mode: capacitor keeps the value steady during ADC conversion.", 8, italic=True)
    ax.set_ylim(-3, 48)
    save(f, "sample_hold")

def d_8253():
    f, ax = fig(10, 6)
    box(ax, 3, 8, 20, 40, "Data bus\nbuffer\nD0-D7", "blue", 9)
    box(ax, 28, 30, 20, 18, "Read/Write\nlogic\nRD WR CS A0 A1", "yellow", 8)
    box(ax, 28, 8, 20, 18, "Control word\nregister", "pink", 9)
    for i in range(3):
        y = 38 - i * 14
        box(ax, 58, y, 18, 10, "Counter %d" % i, "green", 9)
        arrow(ax, 48, y + 5, 58, y + 5, style="-")
        arrow(ax, 54, y + 12 if False else y, 54, y) if False else None
        txt(ax, 85, y + 5, "CLK%d GATE%d\nOUT%d" % (i, i, i), 7.5, ha="left")
    arrow(ax, 23, 28, 28, 28, both=True)
    txt(ax, 50, 54, "8253 PIT: three independent 16-bit down counters", 11, bold=True, color=C["edge"])
    ax.set_ylim(2, 58)
    save(f, "block_8253")

def d_8253_modes():
    f, ax = fig(11, 8.5)
    u = 8
    modes = [("Mode 0: Interrupt on terminal count", [(0, 2), (1, 0)]),
             ("Mode 1: Programmable one-shot", None), ("Mode 2: Rate generator", None), ("Mode 3: Square wave", None)]
    y = 66
    # Mode0: low until count done then high
    txt(ax, 2, y + 6, "Mode 0: Interrupt on terminal count (OUT goes high after count)", 8.5, ha="left", bold=True)
    wave(ax, 20, y - 2, [(0, 5), (1, 5)], 6, u, "OUT")
    y = 48
    txt(ax, 2, y + 10, "Mode 1: Hardware retriggerable one-shot (OUT low for N clocks after GATE trigger)", 8.5, ha="left", bold=True)
    wave(ax, 20, y, [(1, 2), (0, 4), (1, 4)], 6, u, "OUT")
    y = 30
    txt(ax, 2, y + 10, "Mode 2: Rate generator (divide by N, one-clock low pulse)", 8.5, ha="left", bold=True)
    wave(ax, 20, y, [(1, 4), (0, 1), (1, 4), (0, 1), (1, 1)], 6, u, "OUT")
    y = 12
    txt(ax, 2, y + 10, "Mode 3: Square wave generator (50% duty cycle)", 8.5, ha="left", bold=True)
    wave(ax, 20, y, [(1, 3), (0, 3), (1, 3), (0, 1)], 6, u, "OUT")
    txt(ax, 55, 78, "8253 Operating Modes (Modes 0-3 shown; 4 = S/W strobe, 5 = H/W strobe)", 10, bold=True, color=C["edge"])
    ax.set_ylim(2, 82)
    save(f, "modes_8253")

def d_das():
    f, ax = fig(11, 5)
    labels = [("Sensors /\nTransducers", "green"), ("Signal\nconditioning\n(amplifier, filter)", "yellow"), ("Multiplexer", "orange"), ("Sample &\nHold", "pink"), ("ADC", "blue"), ("Micro-\nprocessor", "purple")]
    for i, (t, c) in enumerate(labels):
        box(ax, 2 + i * 16, 22, 13, 18, t, c, 7.5, True)
        if i < 5: arrow(ax, 15 + i * 16, 31, 18 + i * 16, 31)
    box(ax, 66, 4, 14, 10, "Memory /\nDisplay", "grey", 8)
    box(ax, 82, 4, 14, 10, "Printer /\nPC link", "grey", 8)
    arrow(ax, 82, 22, 73, 14); arrow(ax, 88, 22, 89, 14)
    txt(ax, 50, 47, "Data Acquisition System (DAS) block diagram", 11, bold=True, color=C["edge"])
    txt(ax, 30, 12, "Analog world -> digital data -> stored, displayed or acted upon", 8.5, italic=True)
    ax.set_ylim(0, 51)
    save(f, "das")

def d_alarm():
    f, ax = fig(11, 5.5)
    box(ax, 2, 28, 14, 14, "Temperature\nsensor\n(LM35)", "green", 8, True)
    box(ax, 21, 28, 14, 14, "Amplifier", "yellow", 8)
    box(ax, 40, 28, 14, 14, "ADC 0808", "orange", 9, True)
    box(ax, 59, 28, 16, 14, "8085/8086\n+ 8255 PPI", "blue", 9, True)
    box(ax, 82, 40, 15, 9, "Buzzer\n(alarm)", "pink", 8)
    box(ax, 82, 28, 15, 9, "LED /\nRelay", "pink", 8)
    box(ax, 82, 16, 15, 9, "LCD /\n7-seg display", "grey", 8)
    for x in [16, 35, 54]: arrow(ax, x, 35, x + 5, 35)
    arrow(ax, 75, 38, 82, 44); arrow(ax, 75, 35, 82, 32); arrow(ax, 75, 32, 82, 20)
    box(ax, 59, 8, 16, 10, "ROM (program)\nRAM (data)", "white", 7.5)
    arrow(ax, 67, 18, 67, 28, both=True)
    txt(ax, 50, 54, "Microprocessor based temperature monitor with alarm", 11, bold=True, color=C["edge"])
    ax.set_ylim(4, 58)
    save(f, "alarm")

def d_alarm_flow():
    f, ax = fig(8, 8)
    box(ax, 25, 70, 30, 7, "START: init 8255, ports", "green", 8.5, True)
    box(ax, 22, 58, 36, 7, "Start ADC, wait for EOC", "blue", 8.5)
    box(ax, 22, 46, 36, 7, "Read digital value from port", "blue", 8.5)
    box(ax, 22, 34, 36, 8, "Value > LIMIT ?", "yellow", 9)
    box(ax, 4, 18, 26, 8, "Alarm ON\n(buzzer, red LED)", "pink", 8)
    box(ax, 50, 18, 26, 8, "Alarm OFF\n(green LED)", "green", 8)
    box(ax, 22, 4, 36, 7, "Show value, delay, repeat", "orange", 8.5)
    for a, b in [(70, 65), (58, 53), (46, 42)]: arrow(ax, 40, a, 40, b)
    arrow(ax, 30, 34, 17, 26); txt(ax, 21, 31, "Yes", 8)
    arrow(ax, 50, 34, 63, 26); txt(ax, 59, 31, "No", 8)
    arrow(ax, 17, 18, 30, 11); arrow(ax, 63, 18, 50, 11)
    line(ax, [80, 80, 58 + 0], [7.5, 62, 62]) if False else None
    ax.set_ylim(0, 80)
    save(f, "alarm_flow")

def d_evolution():
    f, ax = fig(11, 5.5)
    chips = [("1971", "4004", "4-bit\n2300 transistors\n740 kHz"), ("1974", "8080/8085", "8-bit\n6500 trans.\n3 MHz"), ("1978", "8086", "16-bit\n29000 trans.\n5-10 MHz"),
             ("1982", "80286", "16-bit\nprotected mode\n6-12 MHz"), ("1985", "80386", "32-bit\n275k trans.\n16-33 MHz"), ("1989", "80486", "32-bit\nFPU + cache\n25-100 MHz"),
             ("1993", "Pentium", "32-bit\nsuperscalar\n60-200 MHz"), ("2006+", "Core / 64-bit", "multi-core\nbillions of\ntransistors")]
    line(ax, [3, 97], [28, 28], lw=3, color="#1F3A5F")
    for i, (y, n, d) in enumerate(chips):
        x = 6 + i * 12.3
        up = i % 2 == 0
        c = ["blue", "green", "orange", "pink", "purple", "yellow", "blue", "green"][i]
        box(ax, x - 5, 33 if up else 7, 11, 13, n + "\n\n" + d, c, 6.3, round_=False)
        txt(ax, x, 28, y, 7.5, bold=True, color="white") if False else None
        ax.plot([x], [28], "o", color="#1F3A5F", ms=8)
        line(ax, [x, x], [28, 33 if up else 20], lw=1)
        txt(ax, x, 52 if up else 2, y, 8.5, bold=True)
    txt(ax, 50, 57, "Evolution of Intel Microprocessors", 12, bold=True, color=C["edge"])
    ax.set_ylim(-2, 60)
    save(f, "evolution")

def d_risc_cisc():
    f, ax = fig(10, 5.5)
    box(ax, 3, 6, 45, 42, "", "blue", round_=False)
    box(ax, 52, 6, 45, 42, "", "orange", round_=False)
    txt(ax, 25, 44, "CISC (e.g. 8085, 8086, x86)", 10, bold=True)
    txt(ax, 75, 44, "RISC (e.g. ARM, MIPS)", 10, bold=True)
    cisc = ["Many complex instructions", "Variable instruction length", "Many addressing modes", "Microcoded control unit", "Few registers", "Memory-to-memory ops allowed", "Less work for compiler"]
    risc = ["Few simple instructions", "Fixed length (32-bit ARM)", "Few addressing modes", "Hard-wired control unit", "Many registers (16+)", "Load/Store architecture", "Easy pipelining, low power"]
    for i, (a, b) in enumerate(zip(cisc, risc)):
        txt(ax, 6, 37 - i * 5, "- " + a, 8, ha="left"); txt(ax, 55, 37 - i * 5, "- " + b, 8, ha="left")
    ax.set_ylim(2, 52)
    save(f, "risc_cisc")

def d_arm_core():
    f, ax = fig(11, 8)
    box(ax, 3, 66, 94, 7, "Data bus (32-bit)  -  Data in / Data out", "grey", 9, True, round_=False)
    box(ax, 5, 54, 24, 8, "Address register", "yellow", 8.5)
    box(ax, 33, 54, 24, 8, "Instruction decoder\n& control logic", "pink", 8)
    box(ax, 61, 54, 34, 8, "Incrementer", "white", 8.5)
    box(ax, 5, 36, 30, 14, "Register bank\nR0-R15 (+ banked)\n2 read ports, 1 write port", "green", 8.5, True)
    box(ax, 40, 44, 22, 6, "A bus", "white", 8, round_=False)
    box(ax, 40, 36, 22, 6, "B bus", "white", 8, round_=False)
    box(ax, 66, 40, 24, 10, "Barrel\nShifter", "orange", 9.5, True)
    box(ax, 50, 22, 28, 10, "ALU\n(Arithmetic Logic Unit)", "blue", 9.5, True)
    box(ax, 5, 22, 24, 8, "Multiplier\n(MAC)", "purple", 8.5)
    box(ax, 82, 22, 14, 10, "CPSR\nflags N Z C V", "yellow", 8)
    box(ax, 5, 6, 90, 8, "Write-back to register bank / address register via ALU bus", "grey", 8.5, round_=False)
    arrow(ax, 35, 46, 40, 47); arrow(ax, 35, 40, 40, 39)
    arrow(ax, 62, 47, 66, 46); arrow(ax, 62, 39, 66, 42) if False else None
    arrow(ax, 78, 40, 72, 32); arrow(ax, 51, 36, 58, 32)
    arrow(ax, 64, 22, 64, 14); arrow(ax, 78, 27, 82, 27)
    txt(ax, 50, 77, "ARM Core Data Flow Model (ARM7/ARM9 style)", 12, bold=True, color=C["edge"])
    ax.set_ylim(2, 81)
    save(f, "arm_core")

def d_barrel():
    f, ax = fig(10, 6)
    ops = [("LSL", "Logical Shift Left", "0 fills right side;\nx2 for each shift", "1011 0011  LSL #2\n= 1100 1100"),
           ("LSR", "Logical Shift Right", "0 fills left side;\n/2 unsigned", "1011 0011  LSR #2\n= 0010 1100"),
           ("ASR", "Arithmetic Shift Right", "Sign bit copied in;\n/2 signed", "1011 0011  ASR #2\n= 1110 1100"),
           ("ROR", "Rotate Right", "Bits that fall off\nre-enter at left", "1011 0011  ROR #2\n= 1110 1100"),
           ("RRX", "Rotate Right Extended", "33-bit rotate\nthrough Carry flag", "C=1, 1011 0011 RRX\n= 1101 1001 (C=1)")]
    for i, (a, b, c, d) in enumerate(ops):
        y = 50 - i * 10
        box(ax, 2, y, 9, 8, a, "orange", 10, True, round_=False)
        txt(ax, 13, y + 4, b, 8.5, ha="left", bold=True)
        txt(ax, 42, y + 4, c, 7.5, ha="left")
        txt(ax, 72, y + 4, d, 7.5, ha="left")
    txt(ax, 50, 60, "ARM Barrel Shifter operations (8-bit demo)", 11, bold=True, color=C["edge"])
    ax.set_ylim(-2, 63)
    save(f, "barrel")

def d_arm_modes():
    f, ax = fig(10, 5.5)
    box(ax, 38, 38, 24, 9, "User (usr)\nnormal program", "green", 9)
    modes = [("FIQ", "fast interrupt"), ("IRQ", "normal interrupt"), ("SVC", "supervisor / SWI / reset"), ("ABT", "memory abort"), ("UND", "undefined instruction"), ("SYS", "privileged user")]
    for i, (a, b) in enumerate(modes):
        box(ax, 3 + i * 16, 14, 14, 14, a + "\n" + b, "orange" if i < 5 else "blue", 7.5, round_=False)
        arrow(ax, 50, 38, 10 + i * 16, 28, both=False, style="<|-|>")
    txt(ax, 50, 8, "Exception modes (privileged) are entered on interrupts, resets, SWI, faults", 8.5, italic=True)
    txt(ax, 50, 52, "ARM processor modes (7 modes)", 11, bold=True, color=C["edge"])
    ax.set_ylim(4, 55)
    save(f, "arm_modes")

def d_cpsr():
    f, ax = fig(10, 4)
    labels = [("N", "Neg"), ("Z", "Zero"), ("C", "Carry"), ("V", "Overflow")]
    for i, (a, b) in enumerate(labels):
        box(ax, 3 + i * 6, 20, 5.5, 8, a, "orange", 10, True, round_=False)
    box(ax, 28, 20, 40, 8, "Reserved / DSP flags (Q, J ...)", "grey", 8.5, round_=False)
    box(ax, 70, 20, 8, 8, "I F T", "yellow", 8.5, round_=False)
    box(ax, 80, 20, 17, 8, "Mode M[4:0]", "blue", 8.5, round_=False)
    txt(ax, 15, 34, "Condition flags (bits 31-28)", 8.5)
    txt(ax, 74, 34, "Control bits (7-0)", 8.5)
    txt(ax, 50, 40, "ARM CPSR (Current Program Status Register, 32-bit)", 10.5, bold=True, color=C["edge"])
    txt(ax, 50, 12, "I = IRQ disable, F = FIQ disable, T = Thumb state", 8.5, italic=True)
    ax.set_ylim(8, 44)
    save(f, "cpsr")

def d_booth():
    f, ax = fig(8, 9)
    box(ax, 25, 80, 30, 6, "START", "green", 9, True)
    box(ax, 12, 68, 56, 8, "A = 0, Q-1 = 0, M = multiplicand,\nQ = multiplier, count = n", "blue", 8)
    box(ax, 22, 56, 36, 8, "Look at (Q0 , Q-1)", "yellow", 9)
    box(ax, 2, 40, 22, 8, "10 :  A = A - M", "pink", 8)
    box(ax, 29, 40, 22, 8, "00 or 11 :\nno operation", "grey", 8)
    box(ax, 56, 40, 22, 8, "01 :  A = A + M", "orange", 8)
    box(ax, 18, 26, 44, 8, "Arithmetic shift right (A, Q, Q-1)", "blue", 8.5)
    box(ax, 22, 14, 36, 8, "count = count - 1 ;\ncount = 0 ?", "yellow", 8.5)
    box(ax, 25, 2, 30, 6, "STOP: result in A,Q", "green", 8.5, True)
    arrow(ax, 40, 80, 40, 76); arrow(ax, 40, 68, 40, 64)
    arrow(ax, 32, 56, 13, 48); arrow(ax, 40, 56, 40, 48); arrow(ax, 48, 56, 67, 48)
    arrow(ax, 13, 40, 30, 34); arrow(ax, 40, 40, 40, 34); arrow(ax, 67, 40, 50, 34)
    arrow(ax, 40, 26, 40, 22); arrow(ax, 40, 14, 40, 8)
    txt(ax, 44, 11, "Yes", 8, ha="left")
    line(ax, [58, 72, 72], [18, 18, 52]); arrow(ax, 72, 52, 65, 56) if False else None
    txt(ax, 70, 30, "No: repeat", 8, rot=90)
    ax.set_ylim(0, 90)
    save(f, "booth")

def d_thumb():
    f, ax = fig(10, 4)
    box(ax, 5, 16, 40, 16, "ARM state\n32-bit instructions\nfull features, fast", "blue", 9.5)
    box(ax, 55, 16, 40, 16, "Thumb state\n16-bit instructions\ncompact code (~30% smaller)", "green", 9.5)
    arrow(ax, 45, 27, 55, 27); arrow(ax, 55, 21, 45, 21)
    txt(ax, 50, 30, "BX", 8, bold=True); txt(ax, 50, 18, "BX", 8, bold=True)
    txt(ax, 50, 38, "ARM and Thumb instruction sets (switch using BX)", 10.5, bold=True, color=C["edge"])
    ax.set_ylim(8, 42)
    save(f, "thumb")

def d_arm_pipeline():
    f, ax = fig(10, 4.5)
    st = ["Fetch", "Decode", "Execute"]
    for r in range(3):
        for c in range(3):
            box(ax, 18 + (r + c) * 14, 30 - r * 9, 13, 7, st[c], ["green", "orange", "blue"][c], 8.5, round_=False)
        txt(ax, 12, 33.5 - r * 9, "Instr %d" % (r + 1), 8.5, ha="center")
    txt(ax, 50, 42, "ARM7 3-stage pipeline", 11, bold=True, color=C["edge"])
    txt(ax, 50, 2, "PC points 2 instructions (8 bytes) ahead of the one being executed", 8.5, italic=True)
    ax.set_ylim(0, 46)
    save(f, "arm_pipeline")

def all2():
    for k, v in list(globals().items()):
        if k.startswith("d_") and callable(v):
            v()

if __name__ == "__main__":
    all2()
