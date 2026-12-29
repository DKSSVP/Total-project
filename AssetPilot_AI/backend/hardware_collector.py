import platform
import socket
import subprocess
import json


def run_powershell(command):
    """Execute a read-only PowerShell CIM command."""
    result = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command
        ],
        capture_output=True,
        text=True,
        timeout=30
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())

    return result.stdout.strip()


def get_hardware_info():
    """Collect hardware information from the current Windows computer."""

    computer_command = """
    Get-CimInstance Win32_ComputerSystem |
    Select-Object Manufacturer, Model, Name,
    SystemType,
    @{Name='RAM_GB';Expression={[math]::Round($_.TotalPhysicalMemory / 1GB, 2)}} |
    ConvertTo-Json -Compress
    """

    processor_command = """
    Get-CimInstance Win32_Processor |
    Select-Object -First 1 Name, NumberOfCores,
    NumberOfLogicalProcessors |
    ConvertTo-Json -Compress
    """

    operating_system_command = """
    Get-CimInstance Win32_OperatingSystem |
    Select-Object Caption, Version, OSArchitecture |
    ConvertTo-Json -Compress
    """

    computer = json.loads(run_powershell(computer_command))
    processor = json.loads(run_powershell(processor_command))
    operating_system = json.loads(
        run_powershell(operating_system_command)
    )

    asset = {
        "hostname": socket.gethostname(),
        "manufacturer": computer.get("Manufacturer"),
        "model": computer.get("Model"),
        "serial_number": run_powershell(
        "(Get-CimInstance Win32_BIOS).SerialNumber"
        ),
        "system_type": computer.get("SystemType"),
        "ram_gb": computer.get("RAM_GB"),
        "processor": processor.get("Name"),
        "cpu_cores": processor.get("NumberOfCores"),
        "logical_processors": processor.get("NumberOfLogicalProcessors"),
        "operating_system": operating_system.get("Caption"),
        "os_version": operating_system.get("Version"),
        "architecture": operating_system.get("OSArchitecture"),
        "platform": platform.platform(),
        "asset_source": "windows_cim"
    }

    return asset


if __name__ == "__main__":
    try:
        hardware = get_hardware_info()

        print("\n========== ASSETPILOT AI ==========")
        print("WINDOWS HARDWARE DISCOVERY")
        print("==================================")

        print(json.dumps(hardware, indent=4))

    except Exception as error:
        print(f"Hardware discovery failed: {error}")