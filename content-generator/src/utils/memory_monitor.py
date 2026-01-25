# src/utils/memory_monitor.py
import psutil
import torch
from loguru import logger


class MemoryMonitor:
    """Monitor de recursos para 16GB RAM"""

    @staticmethod
    def check_memory() -> dict:
        mem = psutil.virtual_memory()
        return {
            "total_gb": mem.total / (1024**3),
            "available_gb": mem.available / (1024**3),
            "used_percent": mem.percent,
        }

    @staticmethod
    def warn_if_low_memory(threshold_percent: float = 85):
        mem_info = MemoryMonitor.check_memory()
        if mem_info["used_percent"] > threshold_percent:
            logger.warning(f"⚠️  RAM usage high: {mem_info['used_percent']}%")
            # Liberar caché si es necesario
            if torch.backends.mps.is_available():
                torch.mps.empty_cache()
