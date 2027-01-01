# Green broadleaf trees and shrubs as alpha-cut cards for the empty field and the island (blstrees.py does the work). usage: python airtrees.py [model ...]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blstrees as B
B.OUT = os.path.expanduser("~/.cache/air/trees"); G1, G2, G3 = ("#3f6a22", "#5c8a2e"), ("#4f7a2a", "#7a9a3a"), ("#35601f", "#4f7c2c")
B.MODELS = {"tree_small_02": (800, [G1, G2], 2), "island_tree_01": (900, [G3], 1), "island_tree_02": (900, [G1], 1), "island_tree_03": (900, [G2], 1), "jacaranda_tree": (900, [G1], 1), "shrub_03": (380, [G2], 1), "shrub_04": (380, [G1], 1), "shrub_01": (380, [G3], 1), "shrub_02": (380, [G2], 1)}
if __name__ == "__main__": B.main(sys.argv[1:] or list(B.MODELS))
