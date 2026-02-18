import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
import numpy as np

# --- IMPORT MODEL (Jo aapne alag banaya hai) ---
from model import model_matrix_mult

# --- 1. Addresses (Map) ---
BASE_ADDR = 0x40000000
ADDR_CTRL = BASE_ADDR + 0x00
ADDR_STAT = BASE_ADDR + 0x04
ADDR_MAT_A = BASE_ADDR + 0x10
ADDR_MAT_B = BASE_ADDR + 0x50
ADDR_MAT_C = BASE_ADDR + 0x90

# --- 2. Helper Functions ---

async def reset_dut(dut):
    """Reset the Hardware"""
    # Note: Agar aapke hardware me 'presetn' hai to yahan change karna pad sakta hai
    # Lekin main aapke diye gaye code ke hisab se 'rst_n' rakh raha hoon.
    if hasattr(dut, 'rst_n'):
        dut.rst_n.value = 0
    elif hasattr(dut, 'presetn'):
        dut.presetn.value = 0
        
    dut.cs.value = 0
    dut.wen.value = 0
    dut.addr.value = 0
    dut.wdata.value = 0
    await Timer(10, units="ns")
    
    if hasattr(dut, 'rst_n'):
        dut.rst_n.value = 1
    elif hasattr(dut, 'presetn'):
        dut.presetn.value = 1
        
    await RisingEdge(dut.clk)

async def cpu_write(dut, addr, data):
    """Write data like a CPU"""
    dut.addr.value = addr
    dut.cs.value = 1
    dut.wen.value = 1
    dut.wdata.value = int(data)
    await RisingEdge(dut.clk)
    dut.cs.value = 0
    dut.wen.value = 0

async def cpu_read(dut, addr):
    """Read data like a CPU"""
    dut.addr.value = addr
    dut.cs.value = 1
    dut.wen.value = 0
    await RisingEdge(dut.clk)
    # Read data (handle 'z' or 'x' states if necessary)
    try:
        data = dut.rdata.value.integer
    except ValueError:
        data = 0 # Default if unknown
    dut.cs.value = 0
    return data

def to_signed32(val):
    """Handle negative numbers from 32-bit hex"""
    val = val & 0xFFFFFFFF
    if val > 0x7FFFFFFF:
        val -= 0x100000000
    return val

# --- 3. Main Test Logic ---

async def run_matrix_test(dut, mat_A, mat_B, test_name="Test"):
    cocotb.log.info(f"--- Starting {test_name} ---")

    flat_A = mat_A.flatten()
    flat_B = mat_B.flatten()

    # Write Matrix A
    for i in range(16):
        await cpu_write(dut, ADDR_MAT_A + (i*4), flat_A[i])

    # Write Matrix B
    for i in range(16):
        await cpu_write(dut, ADDR_MAT_B + (i*4), flat_B[i])

    # Start Accelerator (Write 1 to Control Register)
    await cpu_write(dut, ADDR_CTRL, 1)

    # Wait for Done (Poll Status Register)
    # Timeout logic add ki hai taake infinite loop na ho
    timeout = 1000
    while timeout > 0:
        status = await cpu_read(dut, ADDR_STAT)
        if (status & 1) == 1:
            break
        await RisingEdge(dut.clk)
        timeout -= 1
    
    if timeout == 0:
        raise Exception("Timeout: Hardware never finished!")

    # Read Result from Hardware
    dut_result = []
    for i in range(16):
        val = await cpu_read(dut, ADDR_MAT_C + (i*4))
        dut_result.append(to_signed32(val))
    
    # Convert Hardware Result to Matrix
    dut_matrix = np.array(dut_result).reshape(4,4)
    
    # --- HERE IS THE CHANGE: Use model.py ---
    expected_matrix = model_matrix_mult(mat_A, mat_B)

    # Compare
    if np.array_equal(dut_matrix, expected_matrix):
        cocotb.log.info(f"{test_name} PASSED! ✅")
    else:
        cocotb.log.error(f"{test_name} FAILED! ❌")
        cocotb.log.error(f"Expected (Model):\n{expected_matrix}")
        cocotb.log.error(f"Got (Hardware):\n{dut_matrix}")
        raise Exception("Output Mismatch")

# --- 4. Running Tests ---

@cocotb.test()
async def full_verification_suite(dut):
    # Clock Setup
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset_dut(dut)

    # Test 1: Basic
    A = np.full((4, 4), 1, dtype=np.int32)
    B = np.full((4, 4), 2, dtype=np.int32)
    await run_matrix_test(dut, A, B, "Basic Test")

    # Test 2: Edge Case Zeros
    A = np.zeros((4,4), dtype=np.int32)
    B = np.random.randint(0, 10, (4,4), dtype=np.int32)
    await run_matrix_test(dut, A, B, "Edge Case: Zeros")

    # Test 3: Edge Case Negative
    A = np.full((4, 4), -1, dtype=np.int32)
    B = np.full((4, 4), 5, dtype=np.int32)
    await run_matrix_test(dut, A, B, "Edge Case: Negative Numbers")

    # Test 4: Random Loop
    cocotb.log.info("--- Starting Random Stress Tests (5 Iterations) ---")
    for i in range(5):
        A = np.random.randint(-10, 10, (4,4), dtype=np.int32)
        B = np.random.randint(-10, 10, (4,4), dtype=np.int32)
        await run_matrix_test(dut, A, B, f"Random Test #{i+1}")