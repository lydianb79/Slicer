"""Picks the plane: PLANE=wing (default) or PLANE=puller. Puts its folder and the shared tools on the path."""
import os, sys
TOOLS = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(TOOLS); PLANE = os.environ.get('PLANE', 'wing'); DIR = os.path.join(ROOT, PLANE); sys.path[:0] = [DIR, TOOLS]
