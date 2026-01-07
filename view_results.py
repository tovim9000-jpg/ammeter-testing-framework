#!/usr/bin/env python3
"""
Script to view test results and open visualizations
"""
import os
import json
import subprocess
import sys
from pathlib import Path


def list_test_results():
    """List all available test results"""
    results_dir = Path("results")
    if not results_dir.exists():
        print("No results directory found. Run tests first!")
        return []

    # filter out files that might have been removed between glob and stat
    json_files = [p for p in results_dir.glob("*.json") if p.exists()]
    # sort by modification time, newest first
    try:
        return sorted(json_files, key=lambda x: x.stat().st_mtime, reverse=True)
    except Exception:
        # fallback to lexicographic sort if stat fails
        return sorted(json_files, key=lambda x: x.name, reverse=True)


def _fmt_amp(val):
    """Format a numeric value as amps with 6 decimal places or return 'N/A'."""
    try:
        if val is None:
            raise TypeError
        return f"{float(val):.6f} A"
    except (TypeError, ValueError):
        return "N/A"


def show_test_summary(json_file):
    """Show summary of a test result"""
    json_path = Path(json_file)
    if not json_path.exists():
        print(f"Test result not found: {json_file}")
        return

    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"Failed to read or parse {json_file}: {e}")
        return

    metadata = data.get('metadata', {})
    analysis = data.get('analysis', {})

    print("\n" + "="*60)
    print(f"Test ID: {metadata.get('test_id', 'N/A')}")
    ammeter_type = str(metadata.get('ammeter_type', 'N/A')).upper()
    print(f"Ammeter Type: {ammeter_type}")
    print(f"Timestamp: {metadata.get('timestamp', 'N/A')}")
    print(f"Measurements: {metadata.get('measurements_count', 0)}")
    print("\nStatistical Summary:")
    print(f"  Mean: {_fmt_amp(analysis.get('mean'))}")
    print(f"  Median: {_fmt_amp(analysis.get('median'))}")
    print(f"  Std Dev: {_fmt_amp(analysis.get('std_dev'))}")
    print(f"  Min: {_fmt_amp(analysis.get('min'))}")
    print(f"  Max: {_fmt_amp(analysis.get('max'))}")
    print("="*60)


def open_plots(test_id):
    """Open all plots for a test ID"""
    plots_dir = Path("results/plots") / test_id

    if not plots_dir.exists():
        print(f"No plots found for test ID: {test_id}")
        return

    plot_files = [
        plots_dir / "time_series.png",
        plots_dir / "histogram.png",
        plots_dir / "box_plot.png"
    ]

    for plot_file in plot_files:
        if plot_file.exists():
            print(f"Opening {plot_file.name}...")
            try:
                if sys.platform == "win32":
                    os.startfile(str(plot_file))
                elif sys.platform == "darwin":
                    subprocess.run(["open", str(plot_file)], check=False)
                else:
                    # linux / other
                    subprocess.run(["xdg-open", str(plot_file)], check=False)
            except FileNotFoundError:
                print(f"Cannot open {plot_file.name}: opener not found. Path: {plot_file}")
            except OSError as e:
                print(f"Failed to open {plot_file.name}: {e}")
            except Exception as e:
                print(f"Unexpected error while opening {plot_file.name}: {e}")
        else:
            print(f"Warning: {plot_file.name} not found")


def main():
    """Main function"""
    import argparse

    parser = argparse.ArgumentParser(
        description="View test results and open visualizations"
    )

    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--list",
        action="store_true",
        help="List all available test results"
    )
    group.add_argument(
        "--test-id",
        type=str,
        help="Test ID to view (opens plots)"
    )
    group.add_argument(
        "--latest",
        action="store_true",
        help="Open plots for the latest test"
    )
    group.add_argument(
        "--summary",
        type=str,
        help="Show summary for a specific test ID"
    )

    args = parser.parse_args()

    if args.list:
        results = list_test_results()
        if not results:
            print("No test results found.")
            return

        print("\nAvailable Test Results:")
        print("-" * 60)
        for i, result_file in enumerate(results, 1):
            test_id = result_file.stem
            try:
                with open(result_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except Exception:
                print(f"{i}. {test_id}   (corrupt or unreadable)")
                continue
            metadata = data.get('metadata', {})
            ammeter_type = str(metadata.get('ammeter_type', 'unknown'))
            timestamp = metadata.get('timestamp', 'N/A')
            print(f"{i}. {test_id}")
            print(f"   Type: {ammeter_type.upper()}, Time: {timestamp}")
        print("-" * 60)

    elif args.test_id:
        json_file = Path("results") / f"{args.test_id}.json"
        if not json_file.exists():
            print(f"Test result not found: {args.test_id}")
            return
        show_test_summary(json_file)
        open_plots(args.test_id)

    elif args.latest:
        results = list_test_results()
        if not results:
            print("No test results found.")
            return

        latest = results[0]
        test_id = latest.stem
        show_test_summary(latest)
        open_plots(test_id)

    elif args.summary:
        json_file = Path("results") / f"{args.summary}.json"
        if json_file.exists():
            show_test_summary(json_file)
        else:
            print(f"Test result not found: {args.summary}")

    else:
        # Default: show latest and open plots
        results = list_test_results()
        if not results:
            print("No test results found. Run tests first!")
            print("\nUsage:")
            print("  python view_results.py --list          # List all tests")
            print("  python view_results.py --latest         # Open latest test plots")
            print("  python view_results.py --test-id <id>   # Open specific test plots")
            return

        latest = results[0]
        test_id = latest.stem
        show_test_summary(latest)
        print("\nOpening plots...")
        open_plots(test_id)


if __name__ == "__main__":
    main()
