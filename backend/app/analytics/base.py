from abc import ABC, abstractmethod


class Analyzer(ABC):
    @abstractmethod
    def analyze(self, *args, **kwargs):
        raise NotImplementedError
