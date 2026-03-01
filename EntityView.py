import tkinter as tk
from tkinter import messagebox
import uuid
from TableView import TableView
from ReflectionHelper import UNDISPLAYABLE_PROPERTY_NAMES
from DataView import DataView
from BaseDatabase import CsvDb
from StoredEntity import StoredEntity
class EntityView(DataView):
    """
    Display a form that allows the user to edit or create entitys.
    This view also allows the opening of relationship views (displaying table of related entities.)
    The forms are beeing generated dynamically based on the provided type.
    """

    database = None
    prefixed_values = None
    is_update = False

    def __init__(self, database: CsvDb, entity_type: type, prefixed_values: dict[str,any]=None, opener:DataView=None,existing_entity: StoredEntity=None, update: bool=None):
        """
        Initializes and displays the form
        database: An object allowing for storing accessing csv files
        entity_type: The type of entity beeing edited in this form
        prefixed_values: Fields that should be prefilled, for an example this can be used for foreign key values (1 to n relationship)
        opener: The gui element which opened this
        existing_entity: In case is update this is the entity which is beeing updated
        update: If this view is opened in the update mode
        """
        typename = entity_type.__name__
        self.root = tk.Tk()
        mapper = database.get_mapper(entity_type)
        friendly_type_name = typename
        if mapper!=None and mapper.friendly_name!=None:
            friendly_type_name=mapper.friendly_name
        self.root.title(f"{friendly_type_name} hinzufügen")
        self.root.geometry("500x400")

        self.boolean_vars = {}
        self.fields = {}
        self.is_update=update

        title_label = tk.Label(
            self.root,
            text=f"{friendly_type_name} hinzufügen",
            font=("Arial", 18)
        )
        title_label.pack(pady=20)

        self.prefixed_values = prefixed_values or {}
        self.opener = opener
        if existing_entity==None:
            # Retrieve a template instance in case its not update mode.
            self.template_instance = database.get_entity_instance(entity_type)
        else:
            self.template_instance= existing_entity

        et = entity_type
        if et is None:
            et = type(existing_entity)
        self._database = database
        self.mapper = self._database.get_mapper(entity_type)
        self._add_foreign_key_buttons()
        self._draw_form()
        super().__init__(database)

    
    def _add_foreign_key_buttons(self):
        """
        If update mode is set, this method first retrieves the relationships from the entity and then displays buttons, which
        allow for navigation to the list view of related entities.
        """
        if self.is_update == False or self.is_update==None:
            return
        if getattr(self.template_instance, "relationships", None):
            for relationship_name, related_table in self.template_instance.relationships.items():
                mapper = self._database.get_mapper(relationship_name)
                name_for_button = relationship_name
                if mapper != None and mapper.friendly_name!=None:
                    name_for_button=mapper.friendly_name
                btn = tk.Button(
                    self.root,
                    text=f"{name_for_button} auswählen",
                    command=lambda rt=related_table, rn=relationship_name:
                        self._open_relationship(rn, rt)
                )
                btn.pack(pady=5)

    def _open_relationship(self, related_table:str, foreign_key_name:str)->None:
        """
        Opens / initializes a view displaying all entities related to this entity (only from one table)
        related_table: Name of the other table
        foreign_key_name: The name of attribute which contains this entities id in the related entities.
        """
        related_view = TableView(
            related_table,
            foreign_key_name,
            self.prefixed_values.get("id") if self.prefixed_values else None,
            self._database,
            opener=self
        )
        related_view.create_table()

    def _validate_int(self, value_if_allowed:str) -> bool:
        """
        Validates that the given value can be converted to an int
        value_if_allowed: string which may only contain  numbers or nothing
        """
        if value_if_allowed == "":
            return True
        try:
            int(value_if_allowed)
            return True
        except ValueError:
            return False

    def _validate_float(self, value_if_allowed: str) -> bool:
        """
        Validates that the given value can be converted to a float
        value_if_allowed: string which may only contain  numbers or nothing
        """
        if value_if_allowed == "":
            return True
        try:
            float(value_if_allowed)
            return True
        except ValueError:
            return False
    def _delete_entity(self):
        """
        Deletes the current entity and then updates the opener view
        """
        self.template_instance.delete_entity()
        if self.opener != None:
            try:
                self.opener.propagate_refresh()
            except:
                print("Fehler, kann vorhergegangenes Fenster nicht aktualisieren")
        self.root.destroy()
    def propagate_refresh(self):
        """
        Propagates refresh to opener (if present)
        """
        if self.opener!=None:
            self.opener.propagate_refresh()

    def _draw_form(self):
        """
        Draws the form fields and prefills them with values from the entity to update / prefilling object.
        """
        for name, value in vars(self.template_instance).items():

            # Interne Felder überspringen
            is_prefixed = name in self.prefixed_values
            
            if self.hide_attribute_in_ui(name,type(self.template_instance)) or is_prefixed==True: 
                continue
      
            metadata = self.mapper._get_mapping_element(name)
            nm = name
         
            if metadata!= None and metadata.friendly_name!=None:
                nm= metadata.friendly_name
            label = tk.Label(self.root, text=nm)
            label.pack()


            # Boolean
            if metadata and metadata.converter == bool:
                if value is None:
                    value = False
                var = tk.BooleanVar(master=self.root, value=bool(value))
                self.boolean_vars[name] = var
                entry = tk.Checkbutton(self.root, text="Aktiv", variable=var)

            # Integer
            elif metadata and metadata.converter == int:
                entry = tk.Entry(self.root)
                entry.config(
                    validate="key",
                    validatecommand=(
                        self.root.register(self._validate_int),
                        "%P"
                    )
                )

            # Float
            elif metadata and metadata.converter == float:
                entry = tk.Entry(self.root)
                entry.config(
                    validate="key",
                    validatecommand=(
                        self.root.register(self._validate_float),
                        "%P"
                    )
                )

            # Default String
            else:
                entry = tk.Entry(self.root)

            entry.pack()
            if value is not None and not isinstance(entry, tk.Checkbutton):
                entry.insert(0, str(value))

            self.fields[name] = entry

        save_btn = tk.Button(
            self.root,
            text="Speichern",
            command=self._save_entity
        )
        save_btn.pack(pady=10)
        if self.is_update == True:
             delete_entity_button = tk.Button(
            self.root,
            text="Löschen",
            command = self._delete_entity
           )
             delete_entity_button.pack(pady=10)

    def _save_entity(self):
        """
        Validates if the entity conforms with business rules and then stores it (in  case of update replace)
        """
        for name, widget in self.fields.items():

            metadata = self.mapper._get_mapping_element(name)

            if isinstance(widget, tk.Entry):

                raw_value = widget.get()

                if raw_value == "":
                    value = None
                elif metadata and metadata.converter and callable(metadata.converter)==True:
                    try:
                        value = metadata.converter(raw_value)
                    except Exception as ex:
                        messagebox.showerror(
                            "Fehler in der Eingabe",
                            f"Feld '{name}' konnte nicht konvertiert werden: {ex}",
                            parent=self.root
                        )
                        return
                else:
                    value = raw_value

            elif isinstance(widget, tk.Checkbutton):
                value = self.boolean_vars[name].get()

            else:
                value = None

            setattr(self.template_instance, name, value)

        # Prefixed values setzen (z.B. FK)
        for k, v in (self.prefixed_values or {}).items():
            setattr(self.template_instance, k, v)

        # ID nur setzen, falls neu und noch nicht vorhanden
        if not self.is_update:
            if getattr(self.template_instance, "id", None) is None:
                self.template_instance.id = uuid.uuid4()

        errors = self.template_instance.get_entity_errors(self.is_update)

        if errors:
            messagebox.showerror(
                "Fehler in der Eingabe",
                "\n".join(errors),
                parent=self.root
            )
            return

        table_name = type(self.template_instance).__name__

        if self.is_update:
            self._database.update_entity(table_name, self.template_instance)
        else:
            self._database.save_data(table_name, [self.template_instance])

        if self.opener is not None:
            self.opener.propagate_refresh()

        self.root.destroy()