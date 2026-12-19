#!/usr/bin/env python3
"""Check frozen results; see reproduce_bounds.py for calculation."""
import sys
from reproduce_bounds import main

if __name__ == "__main__":
    if "--check" not in sys.argv:
        sys.argv.append("--check")
    main()
