from app.analytics.base import AnalyticsProvider
from app.analytics.fake import FakeAnalyticsProvider
from app.config import get_env

def get_provider() -> AnalyticsProvider:
    backend = get_env("ANALYTICS_BACKEND")
    if backend == "fake":
        return FakeAnalyticsProvider()
    raise ValueError(f"ANALYTICS_BACKEND inválido: '{backend}'. Valores aceitos: 'fake'.")

