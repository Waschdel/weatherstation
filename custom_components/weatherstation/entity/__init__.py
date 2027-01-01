"""
Entity package for weatherstation.

Architecture:
    All platform entities inherit from (PlatformEntity, WeatherstationEntity).
    MRO order matters — platform-specific class first, then the integration base.
    Entities read data from coordinator.data and NEVER read the source sensors directly.
    Unique IDs follow the pattern: {entry_id}_{description.key}

See entity/base.py for the WeatherstationEntity base class.
"""

from .base import WeatherstationEntity

__all__ = ["WeatherstationEntity"]
