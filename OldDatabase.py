import importlib
import os

class Database:
    metadata = None

    def __init__(self, metadata):
        self.metadata = metadata
        self.load_data()

    def get_entity_instance(self, table):
        module = importlib.import_module(table)
        cls = getattr(module, table)
        instance = cls(self)
        return instance
    # Umbennenen
    def load_data(self):
        for table in self.metadata:
            print(f"Loading data for table: {table}")
            instance = self.get_entity_instance(table)
            self.ensure_file_exists(f"{table}.csv", instance)

    def ensure_file_exists(self, filename, template):
        if not os.path.exists(filename):
            with open(filename, "w", encoding="utf-8") as f:
                first = True
                exclude = {"relationships", "specialDataTypes","database"}

                for name in sorted(vars(template).keys()):
                    if name in exclude:
                        continue
                    if not first:
                        f.write(",")
                    first = False
                    f.write(name)

    def get_data(self, table, where_matches_name = None,where_matches_value=None):
        filename = f"{table}.csv"
        allowed_lines = None
        if where_matches_name and where_matches_value:
            allowed_lines = self._find_line_numbers_by_column(table, where_matches_name, where_matches_value)
            print(f"Only displaying {table} where {where_matches_name} is {where_matches_value}. got {allowed_lines}")
            if len(allowed_lines)==0:
                return []
        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()
            if not lines:
                print(f"File {filename} is empty.")
                return []

            headers = lines[0].strip().split(",")
            data = []
            current_line_number= 1
            for line in lines[1:]:
                if allowed_lines:
                    if current_line_number not in allowed_lines:
                        current_line_number+=1
                        continue
                    current_line_number+=1
                entity = self.get_entity_instance(table)
                values = line.strip().split(",")
                if len(values) != len(headers) or len(headers)==0:
                    print("Zeile aufgrund abweichender Spaltenanzahl übersprungen")
                    continue
                for i in range(len(headers)):
                    if headers[i] in entity.specialDataTypes:
                        if entity.specialDataTypes[headers[i]] == "int":
                            setattr(entity, headers[i], int(values[i]))
                        elif entity.specialDataTypes[headers[i]] == "float":
                            setattr(entity, headers[i], float(values[i]))
                        elif entity.specialDataTypes[headers[i]] == "bool":
                            print(f"Boolean geladen. val= {values[i]}")
                            setattr(entity, headers[i], values[i] == "True")
                        else:
                            raise ValueError(f"Unsupported special data type {entity.specialDataTypes[headers[i]]} for field {headers[i]} in table {table}.")
                    else: 
                         setattr(entity, headers[i], values[i])
                entity.database = self
                data.append(entity)

            return data
    def update_entity(self, table, entity):
        self.delete_entity_by_id(table, entity.id)
        self.save_data(table, [entity])
    # Rename
    def save_data(self, table, data):
        filename = f"{table}.csv"

        if not data:
            print(f"No data to save for table {table}.")
            return

        self.ensure_file_exists(filename, data[0])

        exclude = {"relationships", "specialDataTypes","database"}

        headers = sorted(k for k in vars(data[0]).keys() if k not in exclude)

        with open(filename, "a", encoding="utf-8") as f:
            for entity in data:
                # f.write("\n")
                if os.path.getsize(filename) > 0:
                   f.write("\n")
                values = [str(getattr(entity, header)) for header in headers]
                f.write(",".join(values))

    def _find_line_numbers_by_column(self, table, column_name, value):
        filename = f"{table}.csv"

        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()
            if not lines:
                print(f"File {filename} is empty.")
                return []

            headers = lines[0].strip().split(",")
            

            if column_name not in headers:
              print(f"Column {column_name} not found in table {table}.")
              return []

        column_index = headers.index(column_name)
    
        matches = []
        for i in range(1, len(lines)):
            values = lines[i].strip().split(",")
            if len(values) == 0:
                print("keine daten in zeile. skip")
                continue
            print(f"Check if line {i}  has {value} in index {column_index}")
            if column_index < len(values) and values[column_index] == value:
                matches.append(i)

        return matches


    def delete_line(self, table, line_number):
        filename = f"{table}.csv"

        with open(filename, "r", encoding="utf-8") as f:
            lines = f.readlines()

        with open(filename, "w", encoding="utf-8") as f:
            for i, line in enumerate(lines):
                if i != line_number:
                    f.write(line)

    def delete_entity_by_id(self, table, id):
        line_numbers = self._find_line_numbers_by_column(table, "id", id)
        if len(line_numbers)>0:
            self.delete_line(table, line_numbers[0])
        else:
            raise ValueError(f"No entity with id {id} found in table {table}.")
