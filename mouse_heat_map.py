import matplotlib.pyplot as plt
import time
import pyautogui
from pynput import mouse
import json
import os
import platform
import getpass
import socket
from datetime import datetime
try:
    import win32gui
    import win32process
    import win32api
    import psutil
    import ctypes
    WINDOWS_AVAILABLE = True
except ImportError:
    WINDOWS_AVAILABLE = False
    print("Warning: win32gui/psutil not available. Application tracking will be disabled.")

# Empty arrays to collect mouse positions over time
x_coords = []
y_coords = []
movement_timestamps = []

# Arrays to collect mouse click positions with timestamps
left_clicks = []
right_clicks = []
middle_clicks = []
click_log = []

# Flag to control tracking
tracking_active = True

def get_system_info():
    """Get system information including user name, access level, Windows version, and system name"""
    system_info = {
        "username": None,
        "access_level": None,
        "windows_version": None,
        "system_name": None
    }
    
    try:
        # Get username
        try:
            system_info["username"] = getpass.getuser()
        except:
            system_info["username"] = os.getenv('USERNAME') or os.getenv('USER') or "Unknown"
        
        # Get system name (hostname/computer name)
        try:
            if WINDOWS_AVAILABLE and platform.system() == "Windows":
                # Try to get computer name using Windows API for more accurate name
                try:
                    system_info["system_name"] = win32api.GetComputerName()
                except:
                    # Fallback to socket hostname
                    system_info["system_name"] = socket.gethostname()
            else:
                # Use socket hostname (cross-platform)
                system_info["system_name"] = socket.gethostname()
        except Exception as e:
            system_info["system_name"] = "Unknown"
        
        # Get Windows version
        if platform.system() == "Windows":
            try:
                if WINDOWS_AVAILABLE:
                    # Get detailed Windows version info using win32api
                    try:
                        version_info = win32api.GetVersionEx()
                        # GetVersionEx returns a tuple: (major, minor, build, platform, service_pack)
                        if isinstance(version_info, tuple) and len(version_info) >= 3:
                            major, minor, build = version_info[0], version_info[1], version_info[2]
                        else:
                            # If it's an object, access attributes
                            major = version_info.dwMajorVersion
                            minor = version_info.dwMinorVersion
                            build = version_info.dwBuildNumber
                        
                        # Map to Windows version names
                        version_map = {
                            (10, 0): "Windows 10/11",
                            (6, 3): "Windows 8.1",
                            (6, 2): "Windows 8",
                            (6, 1): "Windows 7",
                            (6, 0): "Windows Vista",
                            (5, 1): "Windows XP"
                        }
                        
                        version_name = version_map.get((major, minor), f"Windows {major}.{minor}")
                        system_info["windows_version"] = f"{version_name} (Build {build})"
                    except Exception:
                        # Fallback to platform module
                        system_info["windows_version"] = f"{platform.system()} {platform.release()} {platform.version()}"
                else:
                    # Fallback to platform module
                    system_info["windows_version"] = f"{platform.system()} {platform.release()} {platform.version()}"
            except Exception as e:
                system_info["windows_version"] = f"{platform.system()} {platform.release()}"
        else:
            system_info["windows_version"] = f"{platform.system()} {platform.release()}"
        
        # Get user access level (admin or standard user)
        if platform.system() == "Windows":
            try:
                if WINDOWS_AVAILABLE:
                    # Check if user is an administrator
                    is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
                    system_info["access_level"] = "Administrator" if is_admin else "Standard User"
                else:
                    # Try alternative method
                    try:
                        import subprocess
                        result = subprocess.run(['net', 'session'], capture_output=True, text=True)
                        system_info["access_level"] = "Administrator" if result.returncode == 0 else "Standard User"
                    except:
                        system_info["access_level"] = "Unknown"
            except Exception as e:
                system_info["access_level"] = "Unknown"
        else:
            # For non-Windows systems, check if user is root/admin
            try:
                system_info["access_level"] = "Administrator" if os.geteuid() == 0 else "Standard User"
            except:
                system_info["access_level"] = "Unknown"
                
    except Exception as e:
        # If anything fails, at least try to get basic info
        if not system_info["username"]:
            system_info["username"] = "Unknown"
        if not system_info["windows_version"]:
            system_info["windows_version"] = platform.system() if hasattr(platform, 'system') else "Unknown"
        if not system_info["access_level"]:
            system_info["access_level"] = "Unknown"
    
    return system_info

def get_window_info_at_point(x, y):
    """Get window title and process name at the given screen coordinates"""
    if not WINDOWS_AVAILABLE:
        return {"window_title": None, "process_name": None}
    
    try:
        # Get window handle at the point
        hwnd = win32gui.WindowFromPoint((x, y))
        if hwnd:
            # Get window title
            window_title = win32gui.GetWindowText(hwnd)
            
            # Get process name
            try:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                process = psutil.Process(pid)
                process_name = process.name()
            except:
                process_name = None
            
            return {
                "window_title": window_title if window_title else None,
                "process_name": process_name
            }
    except Exception as e:
        return {"window_title": None, "process_name": None}
    
    return {"window_title": None, "process_name": None}

def on_click(x, y, button, pressed):
    """Callback function to track mouse clicks"""
    if pressed and tracking_active:
        timestamp = datetime.now().isoformat()
        button_name = None
        
        if button == mouse.Button.left:
            left_clicks.append((x, y))
            button_name = "left"
        elif button == mouse.Button.right:
            right_clicks.append((x, y))
            button_name = "right"
        elif button == mouse.Button.middle:
            middle_clicks.append((x, y))
            button_name = "middle"
        
        if button_name:
            # Get window/application information at click location
            window_info = get_window_info_at_point(x, y)
            
            click_entry = {
                "timestamp": timestamp,
                "button": button_name,
                "x": x,
                "y": y,
                "window_title": window_info["window_title"],
                "process_name": window_info["process_name"]
            }
            click_log.append(click_entry)

# Start mouse click listener
click_listener = mouse.Listener(on_click=on_click)
click_listener.start()

print("Tracking mouse movement and clicks. Press Ctrl+C to stop and generate heat map...")
start_time = time.time()
try:
    while tracking_active:
        x, y = pyautogui.position()
        x_coords.append(x)
        y_coords.append(y)
        movement_timestamps.append(time.time())
        time.sleep(0.01)  # Small delay to avoid excessive data collection
except KeyboardInterrupt:
    tracking_active = False
    click_listener.stop()
    end_time = time.time()
    print(f"Collected {len(x_coords)} mouse positions")
    print(f"Collected {len(left_clicks)} left clicks, {len(right_clicks)} right clicks, {len(middle_clicks)} middle clicks")
    
    # Calculate average time between mouse movements
    avg_movement_interval = 0.0
    if len(movement_timestamps) > 1:
        movement_intervals = []
        for i in range(1, len(movement_timestamps)):
            interval = movement_timestamps[i] - movement_timestamps[i-1]
            movement_intervals.append(interval)
        avg_movement_interval = sum(movement_intervals) / len(movement_intervals) if movement_intervals else 0.0
    
    # Calculate average time between mouse clicks
    avg_click_interval = 0.0
    if len(click_log) > 1:
        click_intervals = []
        for i in range(1, len(click_log)):
            prev_time = datetime.fromisoformat(click_log[i-1]["timestamp"]).timestamp()
            curr_time = datetime.fromisoformat(click_log[i]["timestamp"]).timestamp()
            interval = curr_time - prev_time
            click_intervals.append(interval)
        avg_click_interval = sum(click_intervals) / len(click_intervals) if click_intervals else 0.0
    
    # Get system information
    system_info = get_system_info()
    
    # Create JSON log structure
    log_data = {
        "session_info": {
            "start_time": datetime.fromtimestamp(start_time).isoformat(),
            "end_time": datetime.fromtimestamp(end_time).isoformat(),
            "duration_seconds": end_time - start_time,
            "username": system_info["username"],
            "access_level": system_info["access_level"],
            "windows_version": system_info["windows_version"],
            "system_name": system_info["system_name"]
        },
        "mouse_clicks": click_log,
        "statistics": {
            "total_movements": len(x_coords),
            "total_clicks": len(click_log),
            "left_clicks": len(left_clicks),
            "right_clicks": len(right_clicks),
            "middle_clicks": len(middle_clicks),
            "avg_time_between_movements_seconds": round(avg_movement_interval, 4),
            "avg_time_between_clicks_seconds": round(avg_click_interval, 4) if avg_click_interval > 0 else None
        }
    }
    
    # Save to JSON file
    json_filename = f"mouse_tracking_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_filename, 'w') as f:
        json.dump(log_data, f, indent=2)
    
    print(f"\nLog saved to: {json_filename}")
    print(f"Average time between movements: {avg_movement_interval:.4f} seconds")
    if avg_click_interval > 0:
        print(f"Average time between clicks: {avg_click_interval:.4f} seconds")

# Create heat map with collected coordinates
if len(x_coords) > 0:
    plt.hexbin(x_coords, y_coords, gridsize=30, cmap='Blues', alpha=0.7)
    plt.colorbar(label="Movement Density")
    
    # Overlay click positions with different markers
    if left_clicks:
        left_x, left_y = zip(*left_clicks)
        plt.scatter(left_x, left_y, c='red', marker='o', s=50, alpha=0.8, label=f'Left Clicks ({len(left_clicks)})', edgecolors='darkred', linewidths=1)
    
    if right_clicks:
        right_x, right_y = zip(*right_clicks)
        plt.scatter(right_x, right_y, c='blue', marker='s', s=50, alpha=0.8, label=f'Right Clicks ({len(right_clicks)})', edgecolors='darkblue', linewidths=1)
    
    if middle_clicks:
        middle_x, middle_y = zip(*middle_clicks)
        plt.scatter(middle_x, middle_y, c='green', marker='^', s=50, alpha=0.8, label=f'Middle Clicks ({len(middle_clicks)})', edgecolors='darkgreen', linewidths=1)
    
    plt.legend()
    plt.title("Mouse Movement Density and Click Positions")
    plt.xlabel("X-axis")
    plt.ylabel("Y-axis")
    plt.show()
else:
    print("No mouse positions collected.")