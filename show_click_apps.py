import json
import sys
from pathlib import Path

def show_click_applications(json_file_path):
    """Display which applications were clicked in the JSON log file"""
    
    # Load JSON file
    try:
        with open(json_file_path, 'r') as f:
            log_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: File '{json_file_path}' not found.")
        return
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in file '{json_file_path}': {e}")
        return
    
    # Check if mouse_clicks exists
    if "mouse_clicks" not in log_data:
        print("Error: 'mouse_clicks' key not found in JSON file.")
        return
    
    clicks = log_data["mouse_clicks"]
    
    if not clicks:
        print("No clicks found in the log file.")
        return
    
    # Display session info if available
    if "session_info" in log_data:
        session = log_data["session_info"]
        print("=" * 80)
        print("SESSION INFORMATION")
        print("=" * 80)
        print(f"Start Time: {session.get('start_time', 'N/A')}")
        print(f"End Time: {session.get('end_time', 'N/A')}")
        print(f"Duration: {session.get('duration_seconds', 'N/A'):.2f} seconds")
        
        # Display system information if available
        if 'username' in session or 'access_level' in session or 'windows_version' in session or 'system_name' in session:
            print("\nSystem Information:")
            if session.get('system_name'):
                print(f"  System Name: {session.get('system_name')}")
            if session.get('username'):
                print(f"  Username: {session.get('username')}")
            if session.get('access_level'):
                print(f"  Access Level: {session.get('access_level')}")
            if session.get('windows_version'):
                print(f"  Windows Version: {session.get('windows_version')}")
        print()
    
    # Display click information
    print("=" * 80)
    print("CLICK INFORMATION")
    print("=" * 80)
    
    # Count clicks by application
    app_counts = {}
    
    for i, click in enumerate(clicks, 1):
        timestamp = click.get("timestamp", "N/A")
        button = click.get("button", "unknown")
        x = click.get("x", "N/A")
        y = click.get("y", "N/A")
        window_title = click.get("window_title")
        process_name = click.get("process_name")
        
        # Determine application identifier
        if window_title:
            app_identifier = window_title
        elif process_name:
            app_identifier = process_name
        else:
            app_identifier = "Unknown"
        
        # Count by application
        if app_identifier not in app_counts:
            app_counts[app_identifier] = {"total": 0, "left": 0, "right": 0, "middle": 0}
        app_counts[app_identifier]["total"] += 1
        app_counts[app_identifier][button] = app_counts[app_identifier].get(button, 0) + 1
        
        # Display click details
        print(f"\nClick #{i}")
        print(f"  Time: {timestamp}")
        print(f"  Button: {button}")
        print(f"  Position: ({x}, {y})")
        if window_title:
            print(f"  Window Title: {window_title}")
        if process_name:
            print(f"  Process: {process_name}")
        if not window_title and not process_name:
            print(f"  Application: Unknown (no window/process info available)")
    
    # Display summary by application
    print("\n" + "=" * 80)
    print("SUMMARY BY APPLICATION")
    print("=" * 80)
    
    if app_counts:
        for app, counts in sorted(app_counts.items(), key=lambda x: x[1]["total"], reverse=True):
            print(f"\n{app}:")
            print(f"  Total Clicks: {counts['total']}")
            if counts['left'] > 0:
                print(f"  Left Clicks: {counts['left']}")
            if counts['right'] > 0:
                print(f"  Right Clicks: {counts['right']}")
            if counts['middle'] > 0:
                print(f"  Middle Clicks: {counts['middle']}")
    else:
        print("No application information available in the log.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        json_file = sys.argv[1]
    else:
        # Find the most recent JSON log file
        json_files = list(Path(".").glob("mouse_tracking_log_*.json"))
        if json_files:
            json_file = str(max(json_files, key=lambda p: p.stat().st_mtime))
            print(f"Using most recent log file: {json_file}\n")
        else:
            print("Error: No JSON log files found in current directory.")
            print("Usage: python show_click_apps.py <json_file_path>")
            sys.exit(1)
    
    show_click_applications(json_file)

