import tkinter as tk
from tkinter import ttk
from Database import Database
from EntityView import EntityView
# Hier kann noch mehr Code normalisiert werden, zudem sollen noch mehr Dinge an init übergeben werden, damit die Klasse nicht so stark von der Datenbank abhängt. Zudem
# Zudem müssen noch die Namen der Methoden angepasst werden.
# Public private nutzen
class Dashboard:

    benoetigte_etcs_punkte = None
    erreichte_etcs_punkte = None
    fehlende_etcs_punkte = None
    durchschnitts_note = None
    studium = None
    study = None
    current_semester = None
    current_semester_index = 1
  #  database = Database(["Study", "Course","Grade", "Topic"])
    def __init__(self, database: Database):
        self.database = database
        self.root = tk.Tk()
        self.root.title("IU Study Dashboard")
        self.desired_grade = 2.0
        self.root.geometry("800x600")
        title_label = tk.Label(self.root, text="IU Study Dashboard", font=("Arial", 24))
        title_label.pack(pady=20)

        add_course_btn = tk.Button(self.root, text="Kurs hinzufügen", command=self.add_course)
        self.previous_semester_button = tk.Button(self.root,text="Letztes Semester", command=self.previous_semester)
        self.next_semester_button = tk.Button(self.root,text="Nächstes Semester", command=self.next_semester)
        self.previous_semester_button.pack(pady=10)
        self.next_semester_button.pack(pady=10)
        add_course_btn.pack(pady=10)
        self.erreichte_etcs_punkte = tk.Label(self.root, text=f"")
        self.achieved_ects_points_of_this_semester = tk.Label(self.root,text=f"" )
        self.load_study_data()

        self.add_current_semester_display()
        self.erreichte_etcs_punkte.pack(pady=10)
        self.achieved_ects_points_of_this_semester.pack(pady=10)
        self.current_grade = tk.Label(self.root, text=f"")
        self.current_grade.pack(pady=10)
        self.current_grade_deviation = tk.Label(self.root,text=f"")
        self.current_grade_deviation.pack(pady=10)
        self.refresh_view()

        self.draw_course_list()
      #  courses = mystudy[0].get_related_entities(self.database,"Course")

    def next_semester(self):
        self.current_semester_index+=1
        self.refresh_view()

    def previous_semester(self):
        if self.current_semester_index==1:
            return
        self.current_semester_index-=1
        self.refresh_view()

    
    def add_current_semester_display(self):
        if self.current_semester is None:
            self.current_semester = tk.Label(self.root,text=f"Semester {self.current_semester_index}")
            self.current_semester.pack(pady=10)
        else:
             self.current_semester.config(text=f"Semester {self.current_semester_index}")        
    
    def add_course(self):
        add_entity = EntityView(self.database, "Course", prefixed_values={"study_id": self.study.id})
      #  add_entity.draw_form()
    def load_study_data(self):
        studies = self.database.get_data("Study")
        if not studies:
            raise ValueError("Fehler, kein Studium ist konfiguriert")
        else:
            self.study = studies[0]
            print(len(studies))
            print("loaded studium")
            self.studium = tk.Label(self.root, text=f"Studium: {self.study.study_name}, Benötigte ECTS: {self.study.required_ects_points}")
            self.studium.pack(pady=10)
    def update_view(self):
        self.refresh_course_list()
        self.refresh_view()
    def refresh_course_list(self):
         print("updating view")
         for item in self.tree.get_children():
             print("deleting item")
             self.tree.delete(item)

    # relevante Kurse neu holen
         self.relevant_courses = self.database.get_data("Course", "study_id", self.study.id)

    # neu einfügen
         for course in self.relevant_courses:
             self.add_course_to_list(course)
    def refresh_view(self):
        self.add_current_semester_display()
        finished_courses = self.get_finished_courses()
        print(f"Finished courses: {[course.course_name for course in finished_courses]}")
        if self.erreichte_etcs_punkte:
            self.erreichte_etcs_punkte.config(text=f"Erreichte ECTS-Punkte: {sum(int(course.ects_points) for course in finished_courses)} / 180")
        if self.achieved_ects_points_of_this_semester:
            current_courses = self.get_finished_courses_of_this_semester()
            print(len(current_courses))
            achieved_ects = sum(int(course.ects_points) for course in current_courses)
            color_ects = "red"
            if achieved_ects >= 15 and achieved_ects <30:
                color_ects = "orange"
            elif achieved_ects >=20:
                color_ects = "green"
            elif achieved_ects < 15:
                color_ects = "red"
            self.achieved_ects_points_of_this_semester.config(text=f"ECTS-Punkte in diesem Semester: {achieved_ects} / 30", fg=color_ects)
        all_finished_courses = self.get_finished_courses()
        grades = [c.get_newest_grade().grade_value for c in all_finished_courses if c.get_newest_grade() != None]
        if self.current_grade and self.current_grade_deviation and len(grades)>0:            
            average = sum(grades) / len(grades)
            average = round(average,2)
            deviation = self.desired_grade - average
            deviation_color = ""

            if deviation >= 2:
                deviation_color = "red"
            elif deviation > 0.5:
                deviation_color = "orange"
            else:
                deviation_color = "green"

            self.current_grade_deviation.config(text=f"Abweichung: {deviation}", fg=deviation_color)
            self.current_grade.config(text=f"{average}")
            
    def propagate_refresh(self):
        self.update_view()
    def on_course_double_click(self, event):
        item_id = self.tree.focus()
        if not item_id:
          return

        course_id = f"{item_id}"

        item_to_open = next(
           (c for c in self.relevant_courses if c.id == course_id),
           None
        )    

        if not item_to_open:
          return

        add_entity = EntityView(
            self.database,
              "Course",
            prefixed_values={"study_id": self.study.id, "id": item_to_open.id},
           opener=self,
           existing_entity= item_to_open,
           update=True
         )
        add_entity.template_instance = item_to_open
        add_entity.is_update = True
        #add_entity.draw_form()

    def add_course_to_list(self,course):
        self.tree.insert("", "end", values=(
                course.course_name,
                course.ects_points,
                course.semester,
                 "Ja" if course.finished_course else "Nein",
                 f"{course.get_completion_score()}%"
                ),                 iid=f"{course.id}"
            )
        self.tree.bind("<Double-1>", self.on_course_double_click)
    def draw_course_list(self):
        self.relevant_courses = self.database.get_data("Course", "study_id", self.study.id)

    # Frame für Tabelle + Button
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True)

    # Tabelle erstellen
        columns = ("course_name", "ects_points", "semester", "finished_course", "completion_score")

        self.tree = ttk.Treeview(frame, columns=columns, show="headings")

    # Spalten definieren
        self.tree.heading("course_name", text="Kursname")
        self.tree.heading("ects_points", text="ECTS")
        self.tree.heading("semester", text="Semester")
        self.tree.heading("finished_course", text="Abgeschlossen")
        self.tree.heading("completion_score", text="Bearbeitungsstand")
        self.tree.column("course_name", width=200)
        self.tree.column("ects_points", width=80, anchor="center")
        self.tree.column("semester", width=100, anchor="center")
        self.tree.column("finished_course", width=120, anchor="center")
        self.tree.column("completion_score", width=120, anchor="center")

    # Daten einfügen
        for course in self.relevant_courses:
          #  self.tree.insert("", "end", values=(
           #     course.course_name,
            #    course.ects_points,
             #   course.semester,
             #    "Ja" if course.finished_course else "Nein"
             #   ))
          #  self.tree.bind("<Double-1>", self.on_course_double_click)
            self.add_course_to_list(course)

        self.tree.pack(fill="both", expand=True, pady=10)
    
    def get_finished_courses_of_this_semester(self):
        print(f"Gettng finished courses of this semester. courses in semester {len(self.get_courses_of_this_semester())}")
        return [c for c in self.get_courses_of_this_semester() if c.finished_course == True]

    def get_courses_of_this_semester(self):
        courses = self.study.get_related_entities("Course")
        return [c for c in courses if c.semester == self.current_semester_index]
    
    def get_finished_courses(self):
        courses = self.database.get_data("Course")
        selected_courses = []
        for course in courses:
            if course.study_id == self.study.id and course.finished_course:
                selected_courses.append(course)
        return selected_courses