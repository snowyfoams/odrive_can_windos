# ODrive CAN API

A lightweight Python API for controlling ODrive motor controllers over CAN bus.

This repository provides a semantic, control-oriented abstraction on top of the official ODrive CAN protocol, allowing users to issue high-level commands (e.g., position, torque, state transitions) without dealing with message IDs, payload packing, or protocol details.

## Features

- **Simple, high-level API** - Focus on control logic, not CAN protocol details
- **Windows CAN Support** - Native Windows implementation with gs_usb and PEAK drivers
- **Cross-platform** - Works on Windows (gs_usb/PEAK) and Linux (SocketCAN)
- **Multiple control modes** - Position, torque, trajectory planning, and more
- **Real-time feedback** - Read encoder position and velocity estimates
- **State management** - Easy transitions between idle, closed-loop, and other states
- **Ready-to-use examples** - Get started quickly with working code

## Installation

### Prerequisites

- Python 3.7+
- ODrive motor controller with CAN bus interface
- CAN adapter (e.g., CANable, PEAK, gs_usb compatible device)

### Install Dependencies

```bash
pip install python-can
```

**Windows only**: Install libusb backend
```bash
pip install libusb-package
```

### Hardware Setup

1. Connect your CAN adapter to your computer
2. Connect the CAN adapter to your ODrive (CANH, CANL, GND)
3. Configure your ODrive for CAN communication (see [ODrive documentation](https://docs.odriverobotics.com/v/latest/can-guide.html))

## Windows CAN Setup (Detailed Guide)

Setting up CAN communication on Windows requires specific drivers and configuration. This section provides a complete guide for Windows users.

### Supported CAN Adapters

This API has been tested with:
- **CANable/CANtact** (gs_usb compatible devices)
- **PEAK PCAN-USB** adapters
- Other gs_usb compatible USB-to-CAN adapters

### Step 1: Install CAN Adapter Drivers

#### For PEAK PCAN-USB Adapters

1. Download and install the PEAK driver from the official website:
   - **Driver Download**: [PEAK-System Drivers](https://www.peak-system.com/Drivers.205.0.html)
   - Choose "PCAN-Basic" or "PCAN-Driver" for Windows
   - Install the driver package (includes DLL libraries needed by python-can)

2. After installation, verify in Device Manager:
   - Open Device Manager (Win + X → Device Manager)
   - Look for "PEAK-System PCAN-USB" under "PEAK-System devices"

3. The PEAK adapter will appear as a CAN interface (e.g., `PCAN_USBBUS1`)

#### For gs_usb Compatible Adapters (CANable, CANtact, etc.)

1. Install the gs_usb Windows driver:
   - Download from [CANable website](https://canable.io/utilities.html) or use Zadig
   - For Zadig method:
     - Download [Zadig](https://zadig.akeo.ie/)
     - Connect your CAN adapter
     - Run Zadig → Options → List All Devices
     - Select your device (e.g., "gs_usb")
     - Select "WinUSB" driver
     - Click "Replace Driver"

2. Verify installation:
   - Device Manager → Universal Serial Bus devices
   - Look for "gs_usb" or your adapter name

### Step 2: Install Python Dependencies

```bash
# Install python-can library
pip install python-can

# Install libusb backend (required for Windows)
pip install libusb-package

# Optional: Install matplotlib for plotting examples
pip install matplotlib
```

### Step 3: Determine Your CAN Channel

Windows assigns channel numbers to CAN adapters. You may need to try different values:

```python
# Try channel 0 first (most common)
bus = init_bus(channel=0, bitrate=250000)

# If that fails, try channel 1, 2, etc.
bus = init_bus(channel=1, bitrate=250000)
```

### Step 4: Configure CAN Bitrate

The bitrate must match your ODrive configuration:

```python
# Standard bitrate is 250 kbps
bus = init_bus(channel=0, bitrate=250000)

# If your ODrive is configured for 500 kbps:
bus = init_bus(channel=0, bitrate=500000)
```

To check/set ODrive CAN bitrate:
```python
# Using odrivetool
odrv0.can.config.baud_rate = 250000
odrv0.save_configuration()
odrv0.reboot()
```

### Step 5: Verify CAN Communication

Run this simple test to verify your setup:

```python
from can_api import *

try:
    # Initialize bus
    bus = init_bus(channel=0, bitrate=250000)
    print("CAN bus initialized successfully!")
    
    # Listen for heartbeat messages (ODrive sends these automatically)
    print("Listening for ODrive heartbeat messages...")
    msg = bus.recv(timeout=5.0)
    
    if msg:
        print(f"Received CAN message!")
        print(f"  ID: 0x{msg.arbitration_id:03X}")
        print(f"  Data: {msg.data.hex()}")
        print("✓ CAN communication working!")
    else:
        print("✗ No messages received. Check connections and ODrive power.")
    
    bus.shutdown()
    
except Exception as e:
    print(f"✗ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Check CAN adapter is connected")
    print("2. Verify drivers are installed")
    print("3. Try different channel numbers (0, 1, 2...)")
    print("4. Ensure ODrive is powered and configured for CAN")
```

### Troubleshooting Windows CAN Issues

**Issue: "No such interface"**
- Solution: Install the correct drivers (PEAK or gs_usb)
- Try different channel numbers: 0, 1, 2, etc.

**Issue: "Access denied" or "Device busy"**
- Solution: Close other applications using the CAN adapter (PCAN-View, etc.)
- Run Python as Administrator

**Issue: "No module named 'libusb_package'"**
- Solution: `pip install libusb-package`

**Issue: "No messages received"**
- Check CAN wiring (CANH, CANL, GND)
- Verify 120Ω termination resistors at both ends of the CAN bus
- Check ODrive is configured for CAN: `odrv0.axis0.config.enable_can_a = True`
- Verify bitrate matches between PC and ODrive

**Issue: PEAK driver not detected**
- Reinstall PEAK driver from [official website](https://www.peak-system.com/Drivers.205.0.html)
- Restart computer after installation
- Check Device Manager for PEAK device

### Using PEAK PCAN-USB Adapters

If you're using a PEAK adapter, you can specify the PEAK interface explicitly:

```python
import can

# Using PEAK PCAN interface (alternative to init_bus)
bus = can.interface.Bus(interface='pcan', channel='PCAN_USBBUS1', bitrate=250000)
```

For most users, the default `init_bus()` function will automatically detect and use the appropriate interface.

## Linux CAN Setup

## Linux CAN Setup

**Linux:**
```bash
# Bring up CAN interface
sudo ip link set can0 type can bitrate 250000
sudo ip link set up can0

# Verify
ip link show can0

# Install python-can
pip install python-can
```

The API will automatically use SocketCAN on Linux systems.

## Quick Start

### Basic Position Control

```python
from can_api import *

# Initialize CAN bus
bus = init_bus(channel=0, bitrate=250000)

# Configure position control with trajectory mode (smooth motion)
set_controller_mode_pos_traj(bus, node_id=0)

# Enter closed-loop control
set_closed_loop(bus, node_id=0)
wait_closed_loop(bus, node_id=0)

# Command position (in turns/revolutions)
set_pos(bus, node_id=0, pos=2.0)  # Move to 2 turns

# Read current position and velocity
result = get_encoder_estimates(bus, node_id=0)
if result:
    pos, vel = result
    print(f"Position: {pos:.3f} turns, Velocity: {vel:.3f} rev/s")

# Cleanup
set_idle(bus, node_id=0)
bus.shutdown()
```

### Basic Torque Control

```python
from can_api import *

# Initialize CAN bus
bus = init_bus(channel=0, bitrate=250000)

# Configure torque control mode
set_controller_mode_torque(bus, node_id=0)

# Enter closed-loop control
set_closed_loop(bus, node_id=0)
wait_closed_loop(bus, node_id=0)

# Apply torque (in Nm)
set_torque(bus, node_id=0, torque=0.5)

# Cleanup
set_torque(bus, node_id=0, torque=0.0)
set_idle(bus, node_id=0)
bus.shutdown()
```

## API Reference

### Bus Initialization

#### `init_bus(channel=0, bitrate=250000)`
Initialize CAN bus interface.

**Parameters:**
- `channel` (int): CAN channel number (default: 0)
- `bitrate` (int): CAN bus bitrate in bps (default: 250000)

**Returns:** CAN bus object

---

#### `flush_rx(bus)`
Flush CAN receive buffer to clear old messages.

### Controller Mode Configuration

#### `set_controller_mode_pos_pass(bus, node_id)`
Set position control with passthrough input mode (fast response, no trajectory planning).

#### `set_controller_mode_pos_traj(bus, node_id)`
Set position control with trajectory mode (smooth motion with trapezoidal velocity profile).

#### `set_controller_mode_torque(bus, node_id)`
Set torque control mode.

#### `set_controller_mode_torque_ramp(bus, node_id)`
Set torque control with ramp input mode.

### Axis State Control

#### `set_closed_loop(bus, node_id)`
Enter closed-loop control mode (motor actively controlled).

#### `set_idle(bus, node_id)`
Enter idle state (motor freewheels).

#### `wait_closed_loop(bus, node_id, timeout=5.0)`
Wait for axis to enter closed-loop state.

**Parameters:**
- `timeout` (float): Maximum time to wait in seconds

**Returns:** `True` if successful, `False` if timeout or error

### Position Control

#### `set_pos(bus, node_id, pos, vel_ff=0, torque_ff=0)`
Set position setpoint.

**Parameters:**
- `pos` (float): Target position in turns (revolutions)
- `vel_ff` (float): Velocity feedforward (optional)
- `torque_ff` (float): Torque feedforward in Nm (optional)

### Torque Control

#### `set_torque(bus, node_id, torque)`
Set torque setpoint.

**Parameters:**
- `torque` (float): Target torque in Nm

### Encoder Feedback

#### `get_encoder_estimates(bus, node_id, timeout=1.0)`
Read encoder position and velocity estimates.

**Returns:**
- `(pos_estimate, vel_estimate)` - Position in turns and velocity in rev/s
- `None` - If timeout occurs

### Utility Functions

#### `gear_deg_to_turns(deg, gear_ratio=15.0)`
Convert degrees to motor turns accounting for gear ratio.

**Parameters:**
- `deg` (float): Angle in degrees
- `gear_ratio` (float): Gear reduction ratio (default: 15:1)

**Returns:** Position in turns

## Examples

See the `/examples` directory for complete working examples:

- [`position_control.py`](examples/position_control.py) - Basic position control
- [`toruqe_control.py`](examples/toruqe_control.py) - Basic torque control  
- [`canpos2.py`](canpos2.py) - Advanced example with real-time plotting for robotic leg control

### Running Examples

```bash
cd examples
python position_control.py
```

## Advanced Usage

### Real-time Monitoring with Plotting

The `canpos2.py` example demonstrates real-time monitoring with matplotlib:

```bash
python canpos2.py
```

Features:
- Real-time position and velocity plotting for multiple motors
- Interactive keyboard control
- Multi-threaded data acquisition (50Hz update rate)
- 2×2 grid display for two motors (hip and knee joints)

### Multiple Motors

```python
# Control multiple motors
for node_id in [0, 1]:
    set_controller_mode_pos_traj(bus, node_id)
    set_closed_loop(bus, node_id)
    wait_closed_loop(bus, node_id)

# Command both motors
set_pos(bus, node_id=0, pos=1.0)
set_pos(bus, node_id=1, pos=-1.0)
```

## Protocol Details

This API implements the ODrive CAN protocol as documented in the [official ODrive documentation](https://docs.odriverobotics.com/v/latest/can-protocol.html).

### Message ID Format

CAN message IDs use the format: `(node_id << 5) | command_id`

### Supported Commands

| Command | ID | Description |
|---------|----|----|
| Heartbeat | 0x01 | Motor status messages |
| Set Axis State | 0x07 | Enter/exit closed-loop control |
| Get Encoder Estimates | 0x09 | Read position and velocity |
| Set Controller Mode | 0x0B | Configure control mode |
| Set Input Position | 0x0C | Position setpoint |
| Set Input Torque | 0x0E | Torque setpoint |

## Troubleshooting

### Windows-Specific Issues

**CAN Bus Not Found on Windows:**
- Ensure PEAK or gs_usb drivers are properly installed (see [Windows CAN Setup](#windows-can-setup-detailed-guide))
- Check Device Manager for CAN adapter device
- Try different channel numbers: `init_bus(channel=0)`, `init_bus(channel=1)`, etc.
- Close other applications using the CAN adapter (PCAN-View, CANalyzer, etc.)
- Run Python as Administrator if you get "Access denied" errors

**PEAK Driver Issues:**
- Download latest driver from [PEAK-System website](https://www.peak-system.com/Drivers.205.0.html)
- Restart computer after driver installation
- Verify in Device Manager: "PEAK-System PCAN-USB" should appear

**gs_usb Driver Issues:**
- Use Zadig to install WinUSB driver for your CAN adapter
- Ensure "libusb-package" is installed: `pip install libusb-package`

### Linux-Specific Issues

**CAN Bus Not Found on Linux:**
```bash
# Bring up CAN interface
sudo ip link set can0 type can bitrate 250000
sudo ip link set up can0

# Verify
ip link show can0
```

### Motor Not Entering Closed-Loop

1. Check that the motor is calibrated: `odrivetool` → `odrv0.axis0.requested_state = AXIS_STATE_FULL_CALIBRATION_SEQUENCE`
2. Verify CAN communication: Check for heartbeat messages
3. Check for errors: The API will print error codes if detected
4. Ensure motor current limit is set appropriately

### Position/Torque Commands Not Working

1. Verify you're in closed-loop mode: `wait_closed_loop()` should return `True`
2. Check controller mode is set correctly
3. Verify position/torque limits in ODrive configuration
4. Check for error flags in heartbeat messages

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## License

This project is provided as-is for educational and research purposes.

## Acknowledgments

- Based on the [ODrive CAN Protocol](https://docs.odriverobotics.com/v/latest/can-protocol.html)
- Uses the [python-can](https://python-can.readthedocs.io/) library

## References

- [ODrive Documentation](https://docs.odriverobotics.com/)
- [ODrive CAN Protocol Guide](https://docs.odriverobotics.com/v/latest/can-guide.html)
- [python-can Documentation](https://python-can.readthedocs.io/)

## Support

For ODrive-specific questions, please refer to the [ODrive Community](https://discourse.odriverobotics.com/).

For issues with this API wrapper, please open an issue on GitHub.
