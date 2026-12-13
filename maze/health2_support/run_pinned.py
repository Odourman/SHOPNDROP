#!/usr/bin/env python3
"""Run HEALTH II or inherited maze tests with the exact archived callback wrapper."""
import sys,importlib.util,runpy
from pathlib import Path
root=Path(__file__).resolve().parent;spec=importlib.util.spec_from_file_location('stella',root/'stella.py');module=importlib.util.module_from_spec(spec);sys.modules['stella']=module;spec.loader.exec_module(module)
script=Path(sys.argv[1]).resolve();sys.argv=sys.argv[1:];sys.path.insert(0,str(script.parent));sys.path.insert(0,str(root.parent));runpy.run_path(str(script),run_name='__main__')
