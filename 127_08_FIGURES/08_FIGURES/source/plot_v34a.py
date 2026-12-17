"""Recreate V34A figures from the already-produced CSV outputs."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
source = Path(__file__).with_name("v34a_plot_source.py")
spec = spec_from_file_location("v34a_plot_source", source)
module = module_from_spec(spec)
spec.loader.exec_module(module)
module.OUT = Path(__file__).resolve().parents[2]
module.make_figures()
