from abc import abstractmethod, ABC

class AbstractCollector(ABC):
    name: str

    @abstractmethod
    def collect(*args, **kwargs) -> dict:
        ...