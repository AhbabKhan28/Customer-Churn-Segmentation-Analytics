"""European Bank customer churn & segmentation analytics.

Reusable analysis logic extracted from the churn dashboard report:
dataset loading/validation, customer segmentation, and churn metrics.
"""

from . import loader, metrics, report, segmentation

__all__ = ["loader", "metrics", "report", "segmentation"]
__version__ = "0.1.0"
