

# RISC-V Toolchain Definitions
CROSS_COMPILE = riscv64-unknown-elf-
CC = $(CROSS_COMPILE)gcc
OBJCOPY = $(CROSS_COMPILE)objcopy

# Compiler Flags
# -march=rv32i: Architecture
# -mabi=ilp32: 32-bit Integers
# -O0: No optimization (debugging ke liye acha hai)
# -g: Debug info
# -Wall: Show warnings
# -ffreestanding: No OS environment
CFLAGS = -march=rv32i -mabi=ilp32 -O0 -g -Wall -ffreestanding

# Linker Flags
# -nostdlib: !!! IMPORTANT !!! (Standard Libs mat dhoondo)
# -nostartfiles: Startup code skip karo
# -Wl,-Ttext=0x00000000: Code 0th address se shuru karo
LDFLAGS = -nostdlib -nostartfiles -Wl,-Ttext=0x00000000

# Targets
all: firmware.elf firmware.hex

firmware.elf: main.c
	$(CC) $(CFLAGS) $(LDFLAGS) main.c -o $@

firmware.hex: firmware.elf
	$(OBJCOPY) -O ihex $< $@

clean:
	rm -f *.elf *.hex *.o
