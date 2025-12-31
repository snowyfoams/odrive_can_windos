"""
ODrive CAN Bus API

Provides high-level functions for position control, torque control, 
and state management over CAN bus.
"""

# Initialize libusb backend for Windows
try:
    import libusb_package
    libusb_package.get_libusb1_backend()
except ImportError:
    pass

import can
import struct
import time
import sys

# -----------------------------------------------------
#   CAN Bus Initialization
# -----------------------------------------------------

def init_bus(channel=0, bitrate=250000):
    """Initialize CAN bus interface"""
    if sys.platform == 'win32':
        bus = can.interface.Bus(channel=channel, interface="gs_usb", bitrate=bitrate)
    else:
        bus = can.interface.Bus("can0", interface="socketcan")
    
    # Flush RX buffer
    while bus.recv(timeout=0) is not None:
        pass
    
    return bus

def flush_rx(bus):
    """Flush CAN receive buffer"""
    count = 0
    while bus.recv(timeout=0) is not None:
        count += 1
    return count

# -----------------------------------------------------
#   Controller Mode Configuration
# -----------------------------------------------------

def set_controller_mode_pos_pass(bus, node_id):
    """Position control + passthrough mode (fast response)"""
    bus.send(can.Message(
        arbitration_id=(node_id << 5 | 0x0B),
        data=struct.pack('<II', 3, 1),   # 3 = POS_CONTROL, 1 = PASSTHROUGH
        is_extended_id=False
    ))

def set_controller_mode_pos_traj(bus, node_id):
    """Position control + trajectory mode (smooth motion)"""
    bus.send(can.Message(
        arbitration_id=(node_id << 5 | 0x0B),
        data=struct.pack('<II', 3, 5),   # 3 = POS_CONTROL, 5 = TRAJECTORY
        is_extended_id=False
    ))

def set_controller_mode_torque(bus, node_id):
    """Torque control mode"""
    bus.send(can.Message(
        arbitration_id=(node_id << 5 | 0x0B),
        data=struct.pack('<I', 1),   # 1 = TORQUE_CONTROL
        is_extended_id=False
    ))

def set_controller_mode_torque_ramp(bus, node_id):
    """Torque control + ramp mode"""
    bus.send(can.Message(
        arbitration_id=(node_id << 5 | 0x0B),
        data=struct.pack('<II', 1, 6),   # 1 = TORQUE_CONTROL, 6 = TORQUE_RAMP
        is_extended_id=False
    ))

# -----------------------------------------------------
#   Axis State Control
# -----------------------------------------------------

def set_closed_loop(bus, node_id):
    """Enter closed-loop control mode"""
    bus.send(can.Message(
        arbitration_id=(node_id << 5 | 0x07),
        data=struct.pack('<I', 8),   # 8 = CLOSED_LOOP_CONTROL
        is_extended_id=False
    ))

def set_idle(bus, node_id):
    """Set axis to idle state"""
    bus.send(can.Message(
        arbitration_id=(node_id << 5 | 0x07),
        data=struct.pack('<I', 1),   # 1 = IDLE
        is_extended_id=False
    ))

def wait_closed_loop(bus, node_id, timeout=5.0):
    """Wait for axis to enter closed-loop state"""
    hb_id = (node_id << 5 | 0x01)
    start = time.time()
    while time.time() - start < timeout:
        msg = bus.recv(timeout=0.1)
        if msg is None:
            continue
        if msg.arbitration_id == hb_id:
            error, state, _, _ = struct.unpack('<IBBB', msg.data[:7])
            print(f"Node {node_id}: state={state}, error={error}")
            if error:
                print(f"Node {node_id}: Error {error}, cannot enter closed-loop")
                return False
            if state == 8:
                print(f"Node {node_id}: Entered closed-loop")
                return True
    print(f"Node {node_id}: Timeout waiting for closed-loop")
    return False

# -----------------------------------------------------
#   Position Control
# -----------------------------------------------------

def set_pos(bus, node_id, pos, vel_ff=0, torque_ff=0):
    """Set position setpoint
    
    Args:
        pos: Position in turns (revolutions)
        vel_ff: Velocity feedforward
        torque_ff: Torque feedforward
    """
    bus.send(can.Message(
        arbitration_id=(node_id << 5 | 0x0C),
        data=struct.pack('<fhh', pos, vel_ff, torque_ff),
        is_extended_id=False
    ))

# -----------------------------------------------------
#   Torque Control
# -----------------------------------------------------

def set_torque(bus, node_id, torque):
    """Set torque setpoint (unit: Nm)"""
    bus.send(can.Message(
        arbitration_id=(node_id << 5 | 0x0E),
        data=struct.pack('<f', torque),
        is_extended_id=False
    ))


# -----------------------------------------------------
#   Encoder Feedback
#   Command ID: 0x09
# -----------------------------------------------------

def get_encoder_estimates(bus, node_id, timeout=1.0):
    """Get encoder position and velocity estimates
    
    Returns:
        tuple: (pos_estimate, vel_estimate) - Position in turns and velocity in rev/s
        None: If timeout occurs
    """
    start = time.time()
    response_id = (node_id << 5 | 0x09)
    
    while time.time() - start < timeout:
        msg = bus.recv(timeout=0.1)
        if msg is None:
            continue
        if msg.arbitration_id == response_id:
            # Parse response: Pos_Estimate (float32) + Vel_Estimate (float32)
            pos_estimate, vel_estimate = struct.unpack('<ff', msg.data[:8])
            return pos_estimate, vel_estimate
    
    print(f"Node {node_id}: Timeout getting encoder estimates")
    return None


# -----------------------------------------------------
#   Utility Functions
# -----------------------------------------------------

def gear_deg_to_turns(deg, gear_ratio=15.0):
    """Convert degrees to turns accounting for gear ratio
    
    Args:
        deg: Angle in degrees
        gear_ratio: Gear reduction ratio (default: 15:1)
    
    Returns:
        Position in turns
    """
    return (deg * gear_ratio) / 360.0
