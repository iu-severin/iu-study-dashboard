from dashboard import Dashboard
from Database import Database
from ReflectionHelper import Mapper, FieldMetadata
from EntityView import EntityView
from Course import Course
from Topic import Topic
from Grade import Grade
from Study import Study


class App:
    """
    Main application bootstrapper.
    Initializes metadata, database and starts the UI.
    """

    def __init__(self):
        self.db = self._initialize_database()

    def _initialize_database(self):
        # -------------------------
        # Study Mapping
        # -------------------------
        study_mapper = Mapper([
            FieldMetadata("required_ects_points", int, "Benötigte ECTS Punkte")
        ], "Studium")

        # -------------------------
        # Course Mapping
        # -------------------------
        course_mapper = Mapper([
            FieldMetadata("ects_points", int, "ECTS Punkte"),
            FieldMetadata("semester", int, "Semester"),
            FieldMetadata("finished_course", bool, "Kurs abgeschlossen"),
            FieldMetadata("course_name", friendly_name="Name")
        ], "Kurs")

        # -------------------------
        # Grade Mapping
        # -------------------------
        grade_mapper = Mapper([
            FieldMetadata("grade_value", float, "Note"),
            FieldMetadata("trial_number", int, "Prüfungsversuch"),
            FieldMetadata("grade_name", friendly_name="Prüfungsname")
        ], "Note")

        # -------------------------
        # Topic Mapping
        # -------------------------
        topic_mapper = Mapper([
            FieldMetadata("completed", bool, "Abgeschlossen"),
            FieldMetadata("topic_name", friendly_name="Thema"),
            FieldMetadata("description", friendly_name="Beschreibung")
        ], "Thema")

        metadata = [Study, Course, Grade, Topic]

        return Database(
            metadata=metadata,
            mappers={
                Study: study_mapper,
                Course: course_mapper,
                Grade: grade_mapper,
                Topic: topic_mapper
            }
        )

    def run(self):
        """
        Starts the application.
        """
        if not self.db.get_data(Study):
            view = EntityView(self.db, Study)
            view.root.mainloop()
        else:
            dashboard = Dashboard(self.db)
            dashboard.root.mainloop()


# ---- Entry Point ----
if __name__ == "__main__":
    app = App()
    app.run()