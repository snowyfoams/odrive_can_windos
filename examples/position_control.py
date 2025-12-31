
# Example: Basic Position Control

# This example demonstrates how to:
# - Initialize the CAN bus
# - Enter closed-loop control mode
# - Command position setpoints
# - Read encoder feedback


# Initialize libusb backend for Windows
try:
    import libusb_package
    libusb_package.get_libusb1_backend()
except ImportError:
    pass

import sys
import os
# Add parent directory to path to import can_api
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from can_api import *
import time

# Initialize CAN bus
bus = init_bus(channel=0, bitrate=250000)

# Flush CAN RX buffer to clear old messages
flush_rx(bus)

# Node ID (default is 0)
NODE_ID = 0

# Configure position control with trajectory planning (smooth motion)
set_controller_mode_pos_traj(bus, NODE_ID)

# Enter closed-loop control
set_closed_loop(bus, NODE_ID)

# Wait for axis to be ready
if not wait_closed_loop(bus, NODE_ID, timeout=5.0):
    print("Failed to enter closed-loop mode")
    bus.shutdown()
    exit(1)

print("System ready!")

# Move to different positions
try:
    # Move to 1 revolution
    print("Moving to 1 turn...")
    set_pos(bus, NODE_ID, pos=1.0)
    time.sleep(2)
    flush_rx(bus)
    # Read current position
    result = get_encoder_estimates(bus, NODE_ID)
    if result:
        pos, vel = result
        print(f"Current position: {pos:.3f} turns, velocity: {vel:.3f} rev/s")
    
    # Move to -1 revolution
    print("Moving to -1 turn...")
    set_pos(bus, NODE_ID, pos=-1.0)
    time.sleep(2)
    flush_rx(bus)
    # Read current position
    result = get_encoder_estimates(bus, NODE_ID)
    if result:
        pos, vel = result
        print(f"Current position: {pos:.3f} turns, velocity: {vel:.3f} rev/s")
    
    # Return to zero
    print("Returning to zero...")
    set_pos(bus, NODE_ID, pos=0.0)
    time.sleep(2)
    
    print("Done!")

except KeyboardInterrupt:
    print("\nInterrupted by user")

finally:
    # Return to idle state
    set_idle(bus, NODE_ID)
    bus.shutdown()
    print("CAN bus closed")


