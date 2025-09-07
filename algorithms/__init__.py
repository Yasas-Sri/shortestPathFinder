# algos/__init__.py
import importlib
import pkgutil

REGISTRY = {}  # name -> callable(graph, start, end) -> result_dict

def register(name):
    def deco(func):
        REGISTRY[name] = func
        return func
    return deco

# auto-import all submodules (astar.py, dijkstra.py, etc.)
def autoload():
    package = __name__
    for _, modname, ispkg in pkgutil.iter_modules(__path__):
        if not ispkg:
            importlib.import_module(f"{package}.{modname}")

# run auto-discovery on import
autoload()
