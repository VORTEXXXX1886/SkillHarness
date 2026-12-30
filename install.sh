#!/usr/bin/env bash
# Easy install for macOS / Linux
set -e
echo "Installing SkillHarness..."
python3 -m pip install -e .
echo ""
echo "Done. Try:"
echo "  python3 -m skillharness.cli list"
echo "  python3 -m skillharness.cli ui"
echo "  python3 -m skillharness.cli test-model --help"
