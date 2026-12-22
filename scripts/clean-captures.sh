#!/usr/bin/env bash
# Run ON THE PI (outside the container). Deletes captured pictures to free
# space, after showing how many there are and asking first.
# Only touches regular image files (.jpg, .jpeg, .png) directly inside
# ~/roboto-chan/captures/. Never subfolders, links or other files.
# Usage: ./scripts/clean-captures.sh
set -euo pipefail

DIR="$HOME/roboto-chan/captures"

if [ ! -d "$DIR" ]; then
    echo "No captures folder ($DIR). Nothing to clean."
    exit 0
fi

find_images() {
    find "$DIR" -maxdepth 1 -type f \
        \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \) "$@"
}

COUNT="$(find_images | wc -l)"
if [ "$COUNT" -eq 0 ]; then
    echo "No pictures in $DIR. Nothing to clean."
    exit 0
fi

BYTES="$(find_images -printf '%s\n' | awk '{s += $1} END {print s}')"
echo "$COUNT picture(s) in $DIR, $(numfmt --to=iec "$BYTES") in total:"
find_images -printf '  %f\n' | sort | head -20
[ "$COUNT" -gt 20 ] && echo "  ... and $((COUNT - 20)) more"
echo "Free space on the SD card: $(df -h --output=avail "$DIR" | tail -1 | tr -d ' ')"

read -r -p "Delete all of them? [y/N] " ANSWER
case "$ANSWER" in
    y|Y|yes|YES)
        find_images -delete
        echo "Deleted $COUNT picture(s)."
        ;;
    *)
        echo "Nothing deleted."
        ;;
esac
