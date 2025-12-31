"""
"""Example: Torque Control

This example demonstrates how to:
- Set up torque control mode
- Command torque setpoints
- Monitor motor response
"""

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

# Node ID
NODE_ID = 0

# Configure torque control mode
set_controller_mode_torque(bus, NODE_ID)

# Enter closed-loop control
set_closed_loop(bus, NODE_ID)

# Wait for axis to be ready
if not wait_closed_loop(bus, NODE_ID, timeout=5.0):
    print("Failed to enter closed-loop mode")
    bus.shutdown()
    exit(1)

print("Torque control ready!")

try:
    # Apply 0.5 Nm torque
    print("Applying 0.5 Nm torque...")
    set_torque(bus, NODE_ID, torque=0.5)
    time.sleep(2)
    
    # Read encoder feedback
    result = get_encoder_estimates(bus, NODE_ID)
    if result:
        pos, vel = result
        print(f"Position: {pos:.3f} turns, velocity: {vel:.3f} rev/s")
    
    # Apply -0.5 Nm torque (reverse direction)
    print("Applying -0.5 Nm torque...")
    set_torque(bus, NODE_ID, torque=-0.5)
    time.sleep(2)
    
    # Read encoder feedback
    result = get_encoder_estimates(bus, NODE_ID)
    if result:
        pos, vel = result
        print(f"Position: {pos:.3f} turns, velocity: {vel:.3f} rev/s")
    
    # Set torque to zero
    print("Setting torque to zero...")
    set_torque(bus, NODE_ID, torque=0.0)
    time.sleep(1)
    
    print("Done!")

except KeyboardInterrupt:
    print("\nInterrupted by user")

finally:
    # Set torque to zero before exiting
    set_torque(bus, NODE_ID, torque=0.0)
    set_idle(bus, NODE_ID)
    bus.shutdown()
    print("CAN bus closed")

