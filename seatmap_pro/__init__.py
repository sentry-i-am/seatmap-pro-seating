from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version('seatmap-pro-seating')
except PackageNotFoundError:
    # The source tree is imported without being installed.
    __version__ = '0.0.0'
