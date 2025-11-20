"""Email Agent - AI-powered email management system with multi-agent intelligence."""

import warnings
import sys

# Suppress warnings from dependencies globally
# Suppress all UserWarnings (includes CrewAI's protected namespace warnings)
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Suppress warnings from specific modules
for module_pattern in ["crewai", "pydantic", "urllib3", "httpx", "httpcore", "h11"]:
    warnings.filterwarnings("ignore", module=module_pattern)

# Also suppress via environment to catch warnings before Python fully starts
import os
os.environ["PYTHONWARNINGS"] = "ignore"

from .__version__ import __author__, __description__, __email__, __version__

__all__ = ["__version__", "__author__", "__email__", "__description__"]
