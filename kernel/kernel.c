#include <stddef.h>
#include <stdint.h>

#define VGA_WIDTH 80
#define VGA_HEIGHT 25
#define VGA_MEMORY ((uint16_t*)0xB8000)

static size_t cursor_row = 0;
static size_t cursor_column = 0;
static uint8_t default_color = 0x0A; /* Light green on black */

static inline uint16_t vga_entry(char c, uint8_t color) {
    return (uint16_t)c | ((uint16_t)color << 8);
}

void clear_screen(void) {
    for (size_t y = 0; y < VGA_HEIGHT; ++y) {
        for (size_t x = 0; x < VGA_WIDTH; ++x) {
            const size_t index = y * VGA_WIDTH + x;
            VGA_MEMORY[index] = vga_entry(' ', default_color);
        }
    }
    cursor_row = 0;
    cursor_column = 0;
}

static void advance_cursor(void) {
    if (++cursor_column >= VGA_WIDTH) {
        cursor_column = 0;
        if (++cursor_row >= VGA_HEIGHT) {
            cursor_row = VGA_HEIGHT - 1;
        }
    }
}

static void newline(void) {
    cursor_column = 0;
    if (++cursor_row >= VGA_HEIGHT) {
        cursor_row = VGA_HEIGHT - 1;
    }
}

void print_char(char c, uint8_t color) {
    if (c == '\n') {
        newline();
        return;
    }

    const size_t index = cursor_row * VGA_WIDTH + cursor_column;
    VGA_MEMORY[index] = vga_entry(c, color);
    advance_cursor();
}

void print_text(const char *s, uint8_t color) {
    for (size_t i = 0; s[i] != '\0'; ++i) {
        print_char(s[i], color);
    }
}

void kernel_main(void) {
    clear_screen();
    print_text("\xf0\x9f\xa7\xa0 AION Kernel loaded successfully\n", default_color);
    print_text("Launching AI environment...\n", default_color);
}
