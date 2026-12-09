"""Source-only ASRS corpus preparation and verified loading."""

from .core import CurationError, curate, load_records, verify
from .acquisition import AcquisitionError, download_asrs
from .statistics import describe_corpus

__version__ = "0.1.0"
__all__ = ["AcquisitionError", "download_asrs", "describe_corpus", "CurationError", "curate", "load_records", "verify"]
