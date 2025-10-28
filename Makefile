CC = i686-elf-gcc
AS = nasm
CFLAGS = -m32 -ffreestanding -O2 -Wall -Wextra
LDFLAGS = -Ttext 0x1000 -nostdlib

all: kernel.bin

kernel.bin: kernel/boot.o kernel/kernel.o
	$(CC) $(LDFLAGS) -o $@ $^ -lgcc

kernel/boot.o: kernel/boot.asm
	$(AS) -f elf32 $< -o $@

kernel/kernel.o: kernel/kernel.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -rf kernel/*.o kernel.bin iso_root AION_OS.iso

.PHONY: all clean
