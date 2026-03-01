import tkinter as tk
from tkinter import ttk
from tkinter import Frame
from Database import Database
from EntityView import EntityView
from Course import Course
from Study import Study
from BaseDatabase import CsvDb
from DataView import DataView

class Dashboard(DataView):
    """
    The main class / window which displays the KPI's and opens CRUD views
    """
    def __init__(self, database: CsvDb):
        """
        database: Reference to the database
        """
        self._database = database
        self.root = tk.Tk()
        self.root.title("IU Study Dashboard")
        self.root.geometry("1000x700")

        self._desired_grade = 2.0
        self._current_semester_index = 1

        self._load_study_data()
        self._build_layout()
        self._refresh_view()
        super().__init__(database)
  
    def _build_layout(self):
        """
        Initializes the view, adds buttons, labels etc.
        """
        # ---------------- HEADER ----------------
        header = tk.Frame(self.root)
        header.pack(fill="x", pady=10, padx=20)

        title = tk.Label(header, text="IU Study Dashboard",
                         font=("Arial", 24, "bold"))
        title.pack(side="left")

        semester_frame = tk.Frame(header)
        semester_frame.pack(side="right")

        tk.Label(semester_frame, text="Semester").pack(side="left")

        tk.Button(semester_frame, text="<",
                  command=self._previous_semester).pack(side="left", padx=5)

        self.current_semester_label = tk.Label(
            semester_frame,
            text=f"{self._current_semester_index}. Semester"
        )
        self.current_semester_label.pack(side="left")

        tk.Button(semester_frame, text=">",
                  command=self._next_semester).pack(side="left", padx=5)

        # ---------------- STUDY INFO ----------------
        study_frame = tk.Frame(self.root)
        study_frame.pack(fill="x", pady=10, padx=20)

        self.study_label = tk.Label(
            study_frame,
            text=f"{self.study.study_name}",
            font=("Arial", 14)
        )
        self.study_label.pack(anchor="w")

        tk.Button(
            study_frame,
            text="Kurs erfassen",
            command=self._add_course
        ).pack(anchor="w", pady=5)

        # ---------------- KPI AREA ----------------
        kpi_frame = tk.Frame(self.root)
        kpi_frame.pack(fill="x", pady=20, padx=20)

        self.kpi_grade = self._create_kpi(kpi_frame, "Notendurchschnitt")
        self.kpi_deviation = self._create_kpi(kpi_frame, "Abweichung")
        self.kpi_total_ects = self._create_kpi(kpi_frame, "ECTS Gesamt")
        self.kpi_semester_ects = self._create_kpi(
            kpi_frame, "ECTS aktuelles Semester"
        )

        # ---------------- COURSE TABLE ----------------
        table_container = tk.Frame(self.root)
        table_container.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Label(table_container, text="Kurse im Semester",
                 font=("Arial", 14, "bold")).pack(anchor="w")

        columns = ("course_name", "ects_points",
                   "semester", "finished_course", "completion_score")

        self.tree = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings"
        )

        self.tree.heading("course_name", text="Name")
        self.tree.heading("ects_points", text="ECTS")
        self.tree.heading("semester", text="Semester")
        self.tree.heading("finished_course", text="Abgeschlossen")
        self.tree.heading("completion_score", text="Fortschritt")

        self.tree.column("course_name", width=250)
        self.tree.column("ects_points", width=80, anchor="center")
        self.tree.column("semester", width=100, anchor="center")
        self.tree.column("finished_course", width=120, anchor="center")
        self.tree.column("completion_score", width=120, anchor="center")

        self.tree.pack(fill="both", expand=True, pady=10)

        self.tree.bind("<Double-1>", self._on_course_double_click)

 
    def _create_kpi(self, parent:Frame, title:str, bg_color:str="#f0f0f0")->dict[str,object]:
        """
        Adds a single kpi element to the KPI view area. Returns the ui element which will later allow for manipulation
        parent: kpi-view-area
        title: Title of the jkpi
        bg_color: The default color of the kpi
        """
        frame = tk.Frame(parent, bg=bg_color, bd=1, relief="ridge")
        frame.pack(side="left", expand=True, fill="both", padx=10)

        value_label = tk.Label(
            frame,
            text="0",
            font=("Arial", 22, "bold"),
            bg=bg_color
        )
        value_label.pack(pady=(10, 0))

        title_label = tk.Label(
            frame,
            text=title,
            bg=bg_color
        )
        title_label.pack(pady=(0, 10))

        return {
            "frame": frame,
            "value": value_label,
            "title": title_label
        }

    def _set_kpi_color(self, kpi_dict: dict[str,object], bg_color: str, fg_color:str="black"):
        """
        Sets a background color to a kpi display
        kpi_dict: The dictionary containing the elements which belong to the KPI
        bg_color: The background color to set
        fg_color: The textcolor
        """
        kpi_dict["frame"].config(bg=bg_color)
        kpi_dict["value"].config(bg=bg_color, fg=fg_color)
        kpi_dict["title"].config(bg=bg_color, fg=fg_color)
    def propagate_refresh(self):
        """
        Refreshes the view (called by EntitiyView views which can be opened)
        """
        self._refresh_view()
 
    def _load_study_data(self):
        """
        Loads the study or throws an error if none is configured
        """
        studies = self._database.get_data(Study)
        if not studies:
            raise ValueError("Kein Studium konfiguriert")
        self.study = studies[0]

    def _refresh_view(self):
        """
        Refreshes the KPI's and the table view.
        """

        self.current_semester_label.config(
            text=f"{self._current_semester_index}. Semester"
        )

        courses = self._database.get_data(Course)
        study_courses = [
            c for c in courses if c.study_id == self.study.id
        ]

        finished_courses = [
            c for c in study_courses if c.finished_course
        ]

        # ---------- KPI calculation ----------
        total_ects = sum(int(c.ects_points or 0)
                         for c in finished_courses)

        semester_courses = [
            c for c in study_courses
            if c.semester == self._current_semester_index
            and c.finished_course
        ]

        semester_ects = sum(int(c.ects_points or 0)
                            for c in semester_courses)

        grades = [
            c.get_newest_grade().grade_value
            for c in finished_courses
            if c.get_newest_grade() is not None
        ]

        average = round(sum(grades) / len(grades), 2) if grades else 0
        deviation = round(self._desired_grade - average, 2)

        # ---------- KPI text configuration ----------
        self.kpi_grade["value"].config(text=str(average))
        self.kpi_deviation["value"].config(text=str(deviation))
        self.kpi_total_ects["value"].config(text=f"{total_ects} / 180")
        self.kpi_semester_ects["value"].config(text=f"{semester_ects} / 30")

        # ---------- KPI color ----------
        if semester_ects >= 20:
            self._set_kpi_color(self.kpi_semester_ects, bg_color="#d6f5d6")  # hellgrün
        elif semester_ects >= 15:
            self._set_kpi_color(self.kpi_semester_ects, bg_color="#ffe8b3")  # hellorange
        else:
            self._set_kpi_color(self.kpi_semester_ects, bg_color="#ffd6d6")  # hellrot

        # Deviation from the grade with different color schema
        if deviation >=0 and average!=0:
            self._set_kpi_color(self.kpi_deviation, bg_color="#d6f5d6")
        elif deviation > -2 and deviation < 0 and average !=0:
            self._set_kpi_color(self.kpi_deviation, bg_color="#ffe8b3")
        else:
            self._set_kpi_color(self.kpi_deviation, bg_color="#ffd6d6")

        if average == 0:
            self._set_kpi_color(self.kpi_grade, bg_color="#f0f0f0")
        elif average <= 2.0:
            self._set_kpi_color(self.kpi_grade, bg_color="#d6f5d6")
        elif average <= 3.0:
            self._set_kpi_color(self.kpi_grade, bg_color="#ffe8b3")
        else:
            self._set_kpi_color(self.kpi_grade, bg_color="#ffd6d6")

        self._set_kpi_color(self.kpi_total_ects, bg_color="#f0f0f0")

        # ---------- Table ----------
        for item in self.tree.get_children():
            self.tree.delete(item)

        for course in [c for c  in study_courses if c.semester == self._current_semester_index]:
            self.tree.insert(
                "",
                "end",
                values=(
                    course.course_name,
                    course.ects_points,
                    course.semester,
                    "Ja" if course.finished_course else "Nein",
                    f"{course.get_completion_score()}%"
                ),
                iid=f"{course.id}"
            )


    def _on_course_double_click(self, event):
        """
        Opens the single entity view (EntityView) for the course which was clicked.
        event: Required as per tkinter specification
        """
        item_id = self.tree.focus()
        if not item_id:
            return

        courses = self._database.get_data(Course)
        course = next((c for c in courses if c.id == item_id), None)

        if not course:
            return

        EntityView(
            self._database,
            Course,
            prefixed_values={"study_id": self.study.id, "id": course.id},
            opener=self,
            existing_entity=course,
            update=True
        )

    def _add_course(self):
        """
        Opens the EntityView view for courses.
        """
        EntityView(
            self._database,
            Course,
            prefixed_values={"study_id": self.study.id},
            opener = self
        )

    def _next_semester(self):
        """
        Increases the current_semester_index by one and refreshes the view.
        """
        self._current_semester_index += 1
        self._refresh_view()

    def _previous_semester(self):
        """
        Decreases the current_semester_index by one and refreshes the view.
        """
        if self._current_semester_index > 1:
            self._current_semester_index -= 1
            self._refresh_view()