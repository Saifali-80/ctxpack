"""Entry point for python -m ctxpack."""

import sys
from ctxpack.cli import main

sys.exit(main(sys.argv[1:]))
