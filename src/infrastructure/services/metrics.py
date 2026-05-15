from __future__ import annotations

from typing import Dict, Optional

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

from core.ports.services import IMetricsCollector

_COUNTERS: Dict[str, Counter] = {}
_HISTOGRAMS: Dict[str, Histogram] = {}
_GAUGES: Dict[str, Gauge] = {}


def _get_counter(name: str, labels: Optional[Dict[str, str]]) -> Counter:
    if name not in _COUNTERS:
        label_names = list(labels.keys()) if labels else []
        _COUNTERS[name] = Counter(name, f"Counter for {name}", label_names)
    return _COUNTERS[name]


def _get_histogram(name: str, labels: Optional[Dict[str, str]]) -> Histogram:
    if name not in _HISTOGRAMS:
        label_names = list(labels.keys()) if labels else []
        _HISTOGRAMS[name] = Histogram(name, f"Histogram for {name}", label_names)
    return _HISTOGRAMS[name]


def _get_gauge(name: str, labels: Optional[Dict[str, str]]) -> Gauge:
    if name not in _GAUGES:
        label_names = list(labels.keys()) if labels else []
        _GAUGES[name] = Gauge(name, f"Gauge for {name}", label_names)
    return _GAUGES[name]


class MetricsCollector(IMetricsCollector):
    def inc_counter(
        self, name: str, value: int = 1, labels: Optional[Dict[str, str]] = None
    ) -> None:
        metric = _get_counter(name, labels)
        if labels:
            metric.labels(**labels).inc(value)
        else:
            metric.inc(value)

    def observe_histogram(
        self, name: str, value: float, labels: Optional[Dict[str, str]] = None
    ) -> None:
        metric = _get_histogram(name, labels)
        if labels:
            metric.labels(**labels).observe(value)
        else:
            metric.observe(value)

    def set_gauge(
        self, name: str, value: float, labels: Optional[Dict[str, str]] = None
    ) -> None:
        metric = _get_gauge(name, labels)
        if labels:
            metric.labels(**labels).set(value)
        else:
            metric.set(value)


def get_metrics_payload() -> bytes:
    return generate_latest()


_COLLECTOR: MetricsCollector | None = None


def get_metrics_collector() -> MetricsCollector:
    global _COLLECTOR
    if _COLLECTOR is None:
        _COLLECTOR = MetricsCollector()
    return _COLLECTOR
