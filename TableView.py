import tkinter as tk
from tkinter import ttk
from ReflectionHelper import UNDISPLAYABLE_PROPERTY_NAMES
from BaseDatabase import CsvDb
from DataView import DataView
class TableView(DataView):
    """
     Displays a list of entities, where a given attribute is equal to a provided value
    """
    def __init__(self, tableName:str, foreignKeyName: str, foreignKeyValue:str, database:CsvDb,opener=None):
        """
        Gets the data and displays the form.
        tableName: Name of the table to display
        foreignKeyName: Name of the attribute in which to search
        foreignKeyValue: Value which all entities must have if they are displayed
        database: Database instance
        opener: Opener view, used to propagate changes
        """
        self._tableName = tableName
        self._database = database
        self._foreignKeyName = foreignKeyName
        self._foreignKeyValue = foreignKeyValue
        self._table = None
        self.opener = opener
        self._current_type = type(self._database.get_entity_instance(tableName))
        self._data = self._database.get_data(
            tableName,
            foreignKeyName,
            foreignKeyValue
        )

        self.root = tk.Tk()
        self.root.title(tableName)
        self._create_toolbar()
        self._create_table()
        self.root.mainloop()
        super().__init__(database)
    def _on_entry_double_click(self, event):
        """
        Opens the single entity view (EntityView) for the row which was clicked. 
        event: Required as per tkinter specification
        """
        item_id = self._table.focus()
        if not item_id:
          return

        course_id = f"{item_id}"

        item_to_open = next(
           (c for c in self._data if c.id == course_id),
           None
        )    

        if not item_to_open:
          return
        from EntityView import EntityView
        add_entity = EntityView(
            self._database,
              self._current_type,
            prefixed_values={ "id": item_to_open.id},
           opener=self,
           existing_entity=item_to_open,
           update=True
         )
        add_entity.template_instance = item_to_open
    def _create_toolbar(self):
        """
        Adds the add element button
        """
        bar = ttk.Frame(self.root)
        bar.pack(fill="x", padx=8, pady=8)

        add_btn = ttk.Button(bar, text="Add", command=self._handle_add)
        add_btn.pack(side="left")
    def propagate_refresh(self):
       """
       Refreshes the table and propagates the update to the opening view
       """
       self._update_view()
       if self.opener!=None:
          try:
            self.opener.propagate_refresh()
          except:
            print("Vorhergegangenes Fenster kann nicht aktualisiert werden")
    def _handle_add(self):
        """
        Opens / creates an EntityView instance
        """
        from EntityView import EntityView
        add_entity = EntityView(self._database, self._current_type, prefixed_values={self._foreignKeyName: self._foreignKeyValue}, opener=self)
    def _update_view(self):
       """
       First removes all entries from the table and then re-adds them.
       """
       self._data = self._database.get_data(
            self._tableName,
            self._foreignKeyName,
            self._foreignKeyValue
        )
       if self._table == None:
          self._create_table()
       else:  
          
          for item in self._table.get_children():
            self._table.delete(item)
          if len(self._data)==0:
             return
          columns = list(vars(self._data[0]).keys())
          columns = [c for c in columns if self.hide_attribute_in_ui(c,type(self._data[0]))==False] 
          self._add_elements_to_table(self._table,columns)
          
       
        
    def _create_table(self):
      """
      Creates the table based on metadata from the mappers
      """
      if not self._data:
        # Return, as when no entities are present, the table dosn't have to be initialized
        return

    # Get attribute names from the first entry which should be displayed, used as template
      mapper = self._database.get_mapper(self._data[0])

      columns = list(vars(self._data[0]).keys())
      columns = [c for c in columns if self.hide_attribute_in_ui(c,type(self._data[0]))==False] 


      tree = ttk.Treeview(
        self.root,
        columns=columns,
        show="headings"
      )
      self._table = tree
      # Filter columns (remove columns excluded in the central blacklist)
      for col in columns:
        column_name = col
        if mapper != None:
           column_name = mapper.get_attribute_friendly_name(column_name)
        tree.heading(col, text=column_name)
        tree.column(col, width=120, anchor="w")

      self._add_elements_to_table(tree,columns)
      tree.pack(fill="both", expand=True)
      tree.bind("<Double-1>", self._on_entry_double_click)
      self._table=tree

    def _add_elements_to_table(self,tree,columns):
        """
        Adds a column to the table.
        tree: Reference to the table
        columns: Columns to write
        """
        for row in self._data:
          if row in UNDISPLAYABLE_PROPERTY_NAMES:
            continue
          tree.insert(
            "",
            tk.END,
            values=[getattr(row, col) for col in columns],
            iid=f"{row.id}"
           )
