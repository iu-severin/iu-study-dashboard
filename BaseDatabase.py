from abc import ABC, abstractmethod
from ReflectionHelper import Mapper
class CsvDb(ABC):
    """
    Abstract BaseClass for CRUD operations. Allows for decoupling of the domain and persistance layer.
    Defines the contract for all database implementations
    """
    def __init__(self):
        super().__init__()
 
    @abstractmethod
    def get_entity_instance(self, table: type | str = None) -> object:
        """
        Returns an empty instance of a storable type.
        """
        pass
    @abstractmethod
    def is_foreign_key(self, table: type, field_name: str ) -> bool:
        """
        Checks if a given attribute is a foreign key.
        """
        pass

  
    @abstractmethod
    def get_data(self, table: str | type, where_matches_name=None, where_matches_value=None) -> list[object]:
        """
        Gets matching entities
        """
        pass
    @abstractmethod
    def save_data(self, table: str | type, entities: list[object]):
        """
        Stores entities in the db
        """
        pass
    @abstractmethod
    def update_entity(self, table: str | type, entity: object):
        """
        Replaces a stored entity.
        """
        pass
    @abstractmethod
    def get_mapper(self, table) -> Mapper:
        """
        Returns a mapper object
        """
        pass
    @abstractmethod
    def delete_entity_by_id(self, table: str | type, entity_id):
        """
        Deletes an entity by id
        """
        pass
