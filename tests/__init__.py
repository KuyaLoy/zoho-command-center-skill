"""Lets one test module run on its own from the repo root (python -m unittest tests.test_fix_30): the modules import
zcc_testlib by its bare name, as `discover -s tests` puts this folder on the path. Added in 3.8.0."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
