# Montana pines and firs as alpha-cut cards for the escape fire hill (blstrees.py does the work). usage: python esctrees.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blstrees as B
B.OUT = os.path.expanduser("~/.cache/esc/trees"); B.MODELS = {"pine_tree_01": (760, [None], 2), "fir_tree_01": (760, [None], 1)}
if __name__ == "__main__": B.main(sys.argv[1:] or list(B.MODELS))
