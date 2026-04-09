"""Package entry point so `python -m grader` works."""

import sys

from .cli import main

sys.exit(main())
