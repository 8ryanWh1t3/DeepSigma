"""Run the same offline preparation for regular and editable setuptools builds."""
import runpy
from pathlib import Path

from setuptools import setup

runpy.run_path(str(Path(__file__).with_name("prepare_core.py")))["prepare"]()
setup()
