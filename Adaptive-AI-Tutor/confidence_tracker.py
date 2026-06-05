from __future__ import annotations

from collections import defaultdict


class ConfidenceTracker:
    def __init__(self):
        self._scores = defaultdict(list)

    def add(self, topic, confidence_score):
        self._scores[str(topic).strip()].append(float(confidence_score))

    def average(self, topic):
        values = self._scores.get(str(topic).strip(), [])
        return round(sum(values) / len(values), 2) if values else 0.0

    def summary(self):
        return {
            topic: round(sum(values) / len(values), 2) if values else 0.0
            for topic, values in self._scores.items()
        }