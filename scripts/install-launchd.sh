#!/bin/bash
# Install launchd job for daily journal generation

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLIST_NAME="com.limitless-journal.plist"
PLIST_SRC="$PROJECT_DIR/$PLIST_NAME"
PLIST_DST="$HOME/Library/LaunchAgents/$PLIST_NAME"

echo "=== Installing Limitless Journal Scheduler ==="
echo ""

# Check if plist exists
if [ ! -f "$PLIST_SRC" ]; then
    echo "Error: $PLIST_SRC not found"
    exit 1
fi

# Unload existing job if present
if launchctl list | grep -q "com.limitless-journal"; then
    echo "Unloading existing job..."
    launchctl unload "$PLIST_DST" 2>/dev/null || true
fi

# Copy plist to LaunchAgents
echo "Copying plist to ~/Library/LaunchAgents/"
cp "$PLIST_SRC" "$PLIST_DST"

# Load the job
echo "Loading launchd job..."
launchctl load "$PLIST_DST"

echo ""
echo "=== Installation Complete ==="
echo ""
echo "The journal will be generated daily at 6:00 AM (JST)"
echo ""
echo "To check status:"
echo "  launchctl list | grep limitless"
echo ""
echo "To manually trigger:"
echo "  launchctl start com.limitless-journal"
echo ""
echo "To uninstall:"
echo "  launchctl unload ~/Library/LaunchAgents/$PLIST_NAME"
echo "  rm ~/Library/LaunchAgents/$PLIST_NAME"
