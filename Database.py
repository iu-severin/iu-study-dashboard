import importlib
import os
from typing import Dict
from ReflectionHelper import Mapper, RESERVED_PROPERTY_NAMES  # dein neues Modul
from StoredEntity import StoredEntity
from BaseDatabase import CsvDb
class Database(CsvDb):
    """
    This class manages CRUD of the storable entities.
    """
    def __init__(self, metadata: list[type], mappers: Dict[str, Mapper]):
        """
        metadata: List of storable types
        mappers: Dictionary containing additional mapping information for the types
        """
        self._metadata = metadata
        self._mappers = mappers
        self._initialize()
        super().__init__()



    def _validate_csv_headers(self, table: str | type) -> None:
      """
      This method checks that the header of a csv file is matching the current version of the entity which is stored in that file.
      table: Either the name of the table or a type -> Typename is equal to  the csv Filename 
      """
      tbl_type = self._resolve_table_type(table)
      filename = f"{tbl_type.__name__}.csv"

      if not os.path.exists(filename):
        return 

    
      template = self.get_entity_instance(tbl_type)
      # Get the csv header which is required for the entity to be processed correctly
      expected = self._mappers[tbl_type].get_headers_from_entity(template)

      with open(filename, "r", encoding="utf-8") as f:
        first_line = f.readline().strip()

      actual = first_line.split(",") if first_line else []

    # If the header column in the csv file differs from the current one, the schema has been changed. manual intervention is needed.
    # Either the code needs to be changed or the csv file.
      if actual != expected:
        raise ValueError(
            f"CSV header mismatch for {tbl_type.__name__}.\n"
            f"Expected: {expected}\n"
            f"Actual:   {actual}"
        )

    def get_entity_instance(self, table: type | str = None) -> StoredEntity:
        """
        This function generates an instance of a certain entity type / table
        table: Either the correect type of which an instance should be created or the name of the type
        """
       
        target_type = self._resolve_table_type(table) 
        return target_type(self)
    def is_foreign_key(self, table: type, field_name: str ) -> bool:
        """
        This function checks whetever the provided field_name is a foreign key (referencing another table).
        This information can be used to hide fields or prevent users from entering invalid foreign key values.
        Returns true if it's a foreign key
        table: The name of the entity which holds the field
        field_name: The name of the potential foreign_key
        """
        for tbl in self._metadata:
            inst = self.get_entity_instance(table=tbl)
            if table in inst.relationships:
                rel = inst.relationships[table]
                if rel==field_name:
                    return True
                
        return False

    def _initialize(self):
        """
        Initializes the storage-csv-files for all storable types
        """
        for table in self._metadata:
            instance = self.get_entity_instance(table = table)
            self._ensure_file_exists(f"{table.__name__}.csv", instance)
            # Will throw an error on db initialization, if the header dosn't match the current code.
            self._validate_csv_headers(table)


    def _ensure_file_exists(self, filename: str, template: object):
        """
        Ensures that the csv file exists, if not, the file is created including the header line.
        filename: The filename of the csv file
        template: A template entity which is used to retrieve the header
        """
    
        if not os.path.exists(filename):
            mapper = self._mappers[type(template)]
            headers = mapper.get_headers_from_entity(template)

            with open(filename, "w", encoding="utf-8") as f:
                f.write(",".join(headers))

    def _resolve_table_type(self, table_ref: str | type) -> type:
      """
     Returns the type of a table. Throws an exception if the type doesn't exist. This allows for more dynamic usage of types,
     a class which accesses the database dosn't have t reference the type irself, it's enought to know the name.
     table_ref: Either already a type, a string name of a type, or an instance.
     """

    # already a class
      if isinstance(table_ref, type):
        return table_ref

    # string name -> search in metadata
      if isinstance(table_ref, str):
        for t in self._metadata:
            if t.__name__ == table_ref:
                return t
        raise ValueError(f"Unknown table name: {table_ref}")

      return type(table_ref)
    def get_data(self, table: str | type, where_matches_name=None, where_matches_value=None) -> list[StoredEntity]:
        """
        Returns rows from a csv file.
        table: Either the name of the csv file or the type to retrieve
        where_matches_name: Allows for searching in a certain csv column, by providing the name
        where_matches_value: The value which must be in the column x for the row to be returned.

        """
        tbltype = self._resolve_table_type(table)
        filename = f"{tbltype.__name__}.csv"
        if not os.path.exists(filename):
            return []

        mapper = self._mappers[tbltype]

        allowed_lines = None
        if where_matches_name and where_matches_value:
            allowed_lines = self._find_line_numbers_by_column(
                tbltype.__name__, where_matches_name, str(where_matches_value)
            )
            if not allowed_lines:
                return []

        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()

        if not lines:
            return []

        headers = lines[0].strip().split(",")

        data = []
        current_line_number = 1

        for line in lines[1:]:

            if allowed_lines and current_line_number not in allowed_lines:
                current_line_number += 1
                continue
            stripped_line = line.strip()
            # Sometimes errors lead to empty csv lines, this prevents a parsing error
            if bool(stripped_line) == False:
                print("Skipped empty row")
                continue
            values = stripped_line.split(",")

            entity = self.get_entity_instance(table= table)
       
            mapper.map_row_to_entity(entity, headers, values)
            entity._database = self

            data.append(entity)
            current_line_number += 1

        return data

    def save_data(self, table: str | type, entities: list[object]) -> None:
        """
        Stores entites in a csv file
        table: The table name or type to store
        entities: The entities that should get stored
        """
        if not entities:
            return
        type_of_entity = self._resolve_table_type(table)
        filename = f"{type_of_entity.__name__}.csv"
        mapper = self._mappers[type_of_entity]

        self._ensure_file_exists(filename, entities[0])

        headers = mapper.get_headers_from_entity(entities[0])

        with open(filename, "a", encoding="utf-8") as f:
            for entity in entities:
                if os.path.getsize(filename) > 0:
                    f.write("\n")
                line = mapper.get_csv_line(entity, headers)
                f.write(line)


    def update_entity(self, table: str | type, entity: object):
        """
        Updates an entity in a csv file
        table: Table name or type
        entity: The object that should get updated
        """
        self.delete_entity_by_id(table, entity.id)
        self.save_data(table, [entity])
    def get_mapper(self, table: str | type) -> Mapper:
        """
        Returns mapping information for a type / table name
        """
        table_type = self._resolve_table_type(table)
        return self._mappers[table_type]

    def delete_entity_by_id(self, table: str | type, entity_id):
        """
        Deletes a row from a csv file, where the id column matches the provided entity_id
        table: The name or type of the column
        entity_id: The id of the entity which should be deleted
        """
        tbl_type = self._resolve_table_type(table)
        table_name = tbl_type.__name__
        # Get the line(s) where the id matches
        line_numbers = self._find_line_numbers_by_column(table_name, "id", str(entity_id))
        if not line_numbers:
            # Throw an error if an entity is not found in a csv file.
            raise ValueError(f"No entity with id {entity_id} found in table {table_name}.")
        
        if len(line_numbers)>1:
            # To prevent the deletation of unwanted entries,  an error is thrown when an id is present more than once.
            raise ValueError("Duplicate key error, not deleting anything")

        self._delete_line(table_name, line_numbers[0])

    def _delete_line(self, table: str, line_number: int):
        """
        Deletes line at position n from the provided file. 
        table: The csv filename from which to delete
        line_number: The line number of the line which should get deleted.
        """
        tbltype = self._resolve_table_type(table)
        filename = f"{tbltype.__name__}.csv"

        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()

        with open(filename, "w", encoding="utf-8") as f:
            for i, line in enumerate(lines):
                if i != line_number:
                    f.write(line)

   
    def _find_line_numbers_by_column(self, table: str, column_name: str, value: str) -> list[int]:
        """
        Returns a list of line numbers where the column n contains value x
        table: Table name
        column_name: Name of the column in which should be searched
        value: The value which should be searched
        """
        filename = f"{table}.csv"

        if not os.path.exists(filename):
            return []

        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()

        if not lines:
            return []

        headers = lines[0].strip().split(",")

        if column_name not in headers:
            return []

        column_index = headers.index(column_name)

        matches = []
        for i in range(1, len(lines)):
            values = lines[i].strip().split(",")
            if column_index < len(values) and values[column_index] == value:
                matches.append(i)

        return matches