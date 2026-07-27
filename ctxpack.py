#!/usr/bin/env python3
"""ctxpack — Context bundling tool for AI coding assistants.

Usage:
    python ctxpack.py --path <folder> --task "<task>" --budget <int> [options]
"""

import sys
from ctxpack.cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
