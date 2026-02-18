#!/bin/bash

# 1. Purani simulation files safai karein (Cleanup)
echo "Cleaning previous builds..."
rm -rf sim_build
rm -f results.xml
make clean

# 2. Simulation start karein
echo "Running Cocotb Simulation..."
make

# 3. Result check
if [ $? -eq 0 ]; then
    echo "-----------------------------------"
    echo "✅ SUCCESS: Simulation Passed!"
    echo "-----------------------------------"
else
    echo "-----------------------------------"
    echo "❌ FAILURE: Errors Detected."
    echo "-----------------------------------"
fi
