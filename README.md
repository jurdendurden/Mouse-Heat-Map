# Mouse Heat Map Tracker

Track your mouse movements and clicks, then visualize them as a heat map. Useful for analyzing your mouse usage patterns, seeing where you click most often, or just creating cool visualizations of your desktop activity.

## What it does

The script runs in the background and tracks everything your mouse does - every movement and every click. When you're done, it generates a heat map showing where you spent the most time moving your mouse, and overlays all your clicks with different markers for left, right, and middle clicks.

All the data gets saved to a JSON file that includes timestamps, coordinates, which applications you clicked on (Windows only), and some basic system info. There's also a utility script to analyze the logs and see which apps you interacted with.

## Getting started

You'll need Python 3.6 or newer. Install the dependencies:

```bash
pip install -r requirements.txt
```

On Windows, you'll want `pywin32` and `psutil` installed if you want application tracking to work. Without them, the script still runs fine but won't capture which windows you clicked on.

## Usage

Just run the script:

```bash
python mouse_heat_map.py
```

Then go about your normal work. The script will track everything in the background. When you're ready to stop, hit `Ctrl+C` and it'll:
- Print some stats about what it collected
- Save everything to a JSON file (named like `mouse_tracking_log_20251204_080957.json`)
- Pop up a heat map visualization

To see which applications you clicked on from a log file, use the analysis script:

```bash
python show_click_apps.py mouse_tracking_log_20251204_080957.json
```

Or just run it without arguments and it'll use the most recent log file it finds.

## What's in the log file

The JSON file has three main sections:

**session_info** - Basic info about the tracking session:
- Start/end times and duration
- Your system name (hostname)
- Your username
- Whether you're running as admin or standard user
- Windows version (if on Windows)

**mouse_clicks** - An array of every click that happened:
- Timestamp
- Which button (left/right/middle)
- Screen coordinates
- Window title and process name (if available on Windows)

**statistics** - Some quick stats like total movements, click counts, and average time between clicks.

Here's what a click entry looks like:

```json
{
  "timestamp": "2025-12-04T08:09:38.548931",
  "button": "left",
  "x": 1238,
  "y": 391,
  "window_title": "Notepad",
  "process_name": "notepad.exe"
}
```

## Technical details

- Mouse position is sampled at 100 Hz (every 0.01 seconds)
- The heat map uses hexagonal binning to show movement density
- Clicks are color-coded: red circles for left, blue squares for right, green triangles for middle
- Application tracking only works on Windows and requires `pywin32` and `psutil`

## Notes

The script works on any platform, but the application/window tracking feature is Windows-only. On other platforms, you'll still get all the movement and click data, just without the window titles and process names.
