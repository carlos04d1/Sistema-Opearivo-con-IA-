#!/bin/bash
set -euo pipefail

echo "🚀 Building AION OS ISO..."

if [ ! -f kernel.bin ]; then
    echo "Kernel binary not found. Building it now..."
    make
fi

workdir="iso_root"
rm -rf "$workdir"
mkdir -p "$workdir/boot/grub"
cp kernel.bin "$workdir/boot/"
cp boot/grub/grub.cfg "$workdir/boot/grub/"

mkdir -p "$workdir/opt/aion"
cp -r opt/aion/. "$workdir/opt/aion/"

if ! command -v grub-mkrescue >/dev/null 2>&1; then
    echo "Error: grub-mkrescue not found. Please install grub-pc-bin and xorriso." >&2
    exit 1
fi

grub-mkrescue -o AION_OS.iso "$workdir"/

echo "✅ AION_OS.iso generated successfully!"
