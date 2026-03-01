from abc import ABC, abstractmethod
from BaseDatabase import CsvDb
from ReflectionHelper import UNDISPLAYABLE_PROPERTY_NAMES

class DataView(ABC):
    def __init__(self, database: CsvDb):
        self._database = database
        super().__init__()

    @abstractmethod
    def propagate_refresh(self):
        """
        Refreshes the data in a view and sends the refresh request to the opening view (if set)
        """
        pass
    
    def hide_attribute_in_ui(self, attribute_name: str, entity_type: type) -> bool:

     if attribute_name in UNDISPLAYABLE_PROPERTY_NAMES:
            return True

     if attribute_name.startswith("_"):
         return True

     if attribute_name == "id":
        return True

     if self._database.is_foreign_key(entity_type, attribute_name):
                return True

     return False