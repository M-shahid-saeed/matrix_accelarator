#include <stdint.h>

// ==========================================
// 1. Hardware Definitions
// ==========================================
#define ACC_BASE 0x40000000
#define REG_CTRL    (*(volatile uint32_t *)(ACC_BASE + 0x00))
#define REG_STATUS  (*(volatile uint32_t *)(ACC_BASE + 0x04))
#define MAT_A_BASE  (ACC_BASE + 0x10)
#define MAT_B_BASE  (ACC_BASE + 0x50)
#define MAT_C_BASE  (ACC_BASE + 0x90)

// ==========================================
// 2. Helper Functions
// ==========================================
void write_mat_A(int index, int32_t value) {
    volatile int32_t *addr = (volatile int32_t *)(MAT_A_BASE + (index * 4));
    *addr = value;
}

void write_mat_B(int index, int32_t value) {
    volatile int32_t *addr = (volatile int32_t *)(MAT_B_BASE + (index * 4));
    *addr = value;
}

int32_t read_mat_C(int index) {
    volatile int32_t *addr = (volatile int32_t *)(MAT_C_BASE + (index * 4));
    return *addr;
}

// ==========================================
// 3. Entry Point
// ==========================================

int main(); // <--- YAHAN CHANGE KIYA HAI (void -> int)

// Linker entry point
void _start() {
    main();       
    while(1);     // Loop forever
}

// ==========================================
// 4. Main Program
// ==========================================
int main() {
    // --- Step 1: Write Matrices ---
    // A = Identity Matrix
    for (int i = 0; i < 16; i++) {
        if (i == 0 || i == 5 || i == 10 || i == 15) 
            write_mat_A(i, 1);
        else 
            write_mat_A(i, 0);
    }

    // B = 1 to 16
    for (int i = 0; i < 16; i++) {
        write_mat_B(i, i + 1);
    }

    // --- Step 2: Start ---
    REG_CTRL = 1;

    // --- Step 3: Poll ---
    while ((REG_STATUS & 1) == 0);

    // --- Step 4: Verify ---
    int error = 0;
    for (int i = 0; i < 16; i++) {
        if (read_mat_C(i) != (i + 1)) error = 1;
    }

    return error;
}