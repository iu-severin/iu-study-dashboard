from abc import ABC, abstractmethod
from typing import Optional, Dict
import uuid
from BaseDatabase import CsvDb
from typing import TypeVar

T = TypeVar("T", bound="StoredEntity")

class StoredEntity(ABC):
    """
    Base calss for storable entities
    """

    def __init__(
        self,
        database: CsvDb,
        id: Optional[uuid.UUID] = None,
        relationships: Optional[Dict[type, str]] = None
    ):
        """
        database: Database instance to load relationships or delete the entity
        id: Id of the entity if it already exists, else a new one is beein generated
        relationships: Dictionary containing entity type names which are related to this entity.
        """

        self._database = database
        self.id = id or uuid.uuid4()

        self.relationships = relationships or {}


    def get_related_entity(self, target: type) -> T:
        """
        Get the entity to which this entity belongs 
        target: Type of the entity which is in the relationship
        """
        foreign_type = self._database.get_entity_instance(target)
        if foreign_type==None:
            # Throw an error if the relationship can't be resolved because there is no such named type
            raise ValueError("error, counterpart dosnt exist")
        #type_name = type(self).__name__
        relationship_to_me = foreign_type.relationships[type(self)]
        if relationship_to_me == None:
            # If the type referenced in this entity can not be found throw an error
            raise ValueError("No relationship found")
        own_foreign_key_value = getattr(self,relationship_to_me)
        
        related_entities = self._database.get_data(
            target,
            where_matches_name="id",
            where_matches_value=own_foreign_key_value
        )
        if len(related_entities) == 0:
            return None

        if len(related_entities) > 1:
            raise ValueError(
                f"Expected exactly one related entity for "
                f"{target}, but found {len(related_entities)}."
            )

        return related_entities[0]

    def get_related_entities(self, target: type) -> list[T]:
        """
        Gets all entites which are related to this entity.
        target: Type of the other table
        """
        self._validate_relationship(target)

        foreign_key_field = self.relationships[target]

        return self._database.get_data(
            target,
            where_matches_name=foreign_key_field,
            where_matches_value=self.id
        )

  
    def _validate_relationship(self, target: type) -> None:
        """
        Checks that there is a relationship with the provided type and that there is a database to resolve it.
        target: type of the relationship
        """
        if target not in self.relationships:
            raise ValueError(
                f"No relationship named '{target}' "
                f"defined for {type(self).__name__}"
            )

        if self._database is None:
            raise ValueError(
                f"Entity '{type(self).__name__}' has no database reference."
            )

   
    @abstractmethod
    def get_entity_errors(self, update_mode: bool = False) -> list[str]:
        """
        Each subclass must have a method which returns error.
        update_mode: If its update mode

        """
        pass

    def delete_entity(self)-> None:
        """
        Deletes the current entitiy and all potentially related entities (where this entity is referenced. meaning N will be deleted)
        """
        if self.relationships != None:
            for relationship in self.relationships:
                entities_to_delete = self.get_related_entities(relationship)
                for entity_to_delete in entities_to_delete:
                    entity_to_delete.delete_entity()
        self._database.delete_entity_by_id(type(self), self.id)