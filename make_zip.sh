#!/usr/bin/env bash
# Create a zip of the project folder
TARGET="telegram-joingate-bot.zip"
echo "Creating ${TARGET}..."
zip -r "$TARGET" . -x "*.git*" -x "$TARGET"
echo "Done: $TARGET"
