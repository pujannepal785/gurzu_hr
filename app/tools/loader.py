import importlib
import pkgutil
import app.tools as tools_pkg


def autodiscover_tools() -> None:
    """
    Walks the app/tools/ package and imports every sub-package.

    Each tool's __init__.py imports its tool.py module,
    which triggers @ToolRegistry.register on the tool class.

    This means: adding a new tool folder = automatic registration.
    No manual registration list to maintain.
    """
    for finder, module_name, is_pkg in pkgutil.walk_packages(
        path=tools_pkg.__path__,
        prefix=tools_pkg.__name__ + ".",
        onerror=lambda name: None,
    ):
        if is_pkg:
            importlib.import_module(module_name)
