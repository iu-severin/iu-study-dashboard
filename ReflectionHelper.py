from dataclasses import dataclass
from typing import Any, Callable, Optional, Type

# Typealias, used to store the constructor of a type / type itself
Converter = Callable[[str], Any]


# Central blacklist containing reserved property names, reserved means they are not beeing stored
RESERVED_PROPERTY_NAMES: set[str] = {
    "relationships",
    "specialDataTypes",
    "database",
    "_mappingInformation",
    "_database"
}
# Central list of properties which shall not be displayed within the UI
UNDISPLAYABLE_PROPERTY_NAMES: set[str] = {
    "relationships","database"
}
@dataclass(frozen=True)
class RelationshipMetadata:
    """
    Instances of this class describe a relationship to a type and which foreign key to use.
    """
    target_type: Type
    foreign_key_name: str


class EntityDescription:
    """
    Instances of this class describe a single storable type
    """
    def __init__(self, entity_type: Type, field_descriptions: list["FieldMetadata"], relationships: RelationshipMetadata):
        """
        entity_type: The type to which the metadata belongs
        field_descriptions: List of field configurations, allowing specialized parsing 
        """
        if entity_type is None:
            raise ValueError("Entity type must not be None.")
        self.entity_type = entity_type
        self.field_descriptions = field_descriptions


# ---------- Field Metadata ----------
@dataclass(frozen=True)
class FieldMetadata:
    """ 
    Stores the converter function to be used for the field with name name. 
    
    """
    name: str
    converter: Optional[Converter] = None
    friendly_name: Optional[str] = None


class Mapper:
    """
    Contains methods for easy mapping of types
    """

    def __init__(self, mapping_information: list[FieldMetadata], friendly_name:str=None):
        self._mapping_information = {
            m.name: m for m in mapping_information
        }
        self.friendly_name = friendly_name

  
    def get_attribute_friendly_name(self,attribute_name:str)-> str:
        """
        Gets the friendly name for an attributre. If no information is present, just returns the technical name.
        attribute_name: Attribute name of the attribute for which the friendly name should be loaded.
        """
        if attribute_name in self._mapping_information:
            element = self._get_mapping_element(attribute_name)
            if element.friendly_name != None:
                return element.friendly_name
            else:
                return attribute_name
    def _get_mapping_element(self, variable_name: str) -> Optional[FieldMetadata]:
        """
        Retrieves a single mapping element if present.
        variable_name: Name for which  potential FieldMetadata should be returned.
        """
        return self._mapping_information.get(variable_name)

    def get_headers_from_entity(self, entity: object) -> list[str]:
        """
             Returns the csv header for an entity
          entity:  Object for which to get the header
         """
        return sorted(
            name for name in vars(entity).keys()
            if name not in RESERVED_PROPERTY_NAMES and name[0]!='_'
        )

 
    def get_csv_line(self, entity: object, headers: list[str]) -> str:
        """
        Returns the csv representation of an entity
        entityy: The entity
        headers: The attribute names which should get serialized
        """
        values: list[str] = []

        for header in headers:
            value = getattr(entity, header, None)
            if type(value)==bool and value == False:
                value=None
            if value is None:
                values.append("")
            else:
                values.append(str(value))

        return ",".join(values)

    def map_row_to_entity(
        self,
        entity: object,
        headers: list[str],
        values: list[str]
    ) -> None:
        """
        Sets csv values to an instance 
        entity: instance on which to write
        headers: Contains the attribute names
        values: The values to write
        """
        if len(headers) != len(values):
            raise ValueError(
                "Column count does not match header count."
            )

        for header, raw_value in zip(headers, values):

            # Blacklist-Attributes that should never be written
            if header in RESERVED_PROPERTY_NAMES:
                continue

            metadata = self._get_mapping_element(header)

            if raw_value == "":
                # Set none if the value in the csv was empty
                setattr(entity, header, None)
                continue

            if metadata and metadata.converter:
                try:
                    # Use the specified converter method
                    if callable(metadata.converter)== False:
                        setattr(entity,header,raw_value)
                    else:
                        converted = metadata.converter(raw_value)
                        setattr(entity, header, converted)
                except Exception as ex:
                    raise ValueError(
                        f"Failed to convert field '{header}' "
                        f"with value '{raw_value}': {ex}"
                    )
            else:
                setattr(entity, header, raw_value)