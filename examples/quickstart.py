import sys
import os

# Add parent directory to sys.path to allow imports if run directly from examples/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from x5lite.engine import X5LiteEngine

x5 = X5LiteEngine()

output = x5.enhance("Hello, this is a test message.")
print(output)
