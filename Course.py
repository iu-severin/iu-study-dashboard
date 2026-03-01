import uuid
from typing import Optional
from StoredEntity import StoredEntity
from Grade import Grade
from Topic import Topic

class Course(StoredEntity):
    """
    Represents a course
    """
    def __init__(
        self,
        database,
        id: Optional[uuid.UUID] = None,
        course_name: Optional[str] = None,
        ects_points: Optional[int] = None,
        study_id: Optional[str] = None,
        semester: Optional[int] = None,
        finished_course: bool = False
    ):
        """
        database: Reference to the database
        id: The id of the course
        course_name: The name of the course
        ects_points: The amount of ects_points this course gives students
        study_id: The id of the study to which the course belongs
        semester: The semester to which the course belongs
        finished_course: If the course has already been finished
        """
        self.course_name = course_name
        self.ects_points = ects_points
        self.study_id = study_id
        self.semester = semester
        self.finished_course = finished_course

        # Pass relationship information to parent for further business logic
        super().__init__(
            database=database,
            id=id,
            relationships={
                Grade: "course_id",
                Topic: "course_id"
            }
        )

 
    def get_grades(self)-> list[Grade]:
        """
        Returns all grades that were achieved in this course
        """
        return self.get_related_entities(Grade)

    def get_newest_grade(self) -> Grade:
        """
        Get the newest grade, which is that grade, which is used to calculate the average grade of a study
        """
        grades = self.get_grades()
        if not grades:
            return None

        return max(grades, key=lambda g: g.trial_number)

    def get_topics(self):
        """
        Get all Topics
        """
        return self.get_related_entities(Topic)

 
    def get_completion_score(self) -> float:
        """
        Returns the percentage of topics, which were completed and that belong to this course
        """
        topics = self.get_topics()

        if not topics:
            return 0.0

        completed_topics = [t for t in topics if t.completed]
        return (len(completed_topics) / len(topics)) * 100


    def get_entity_errors(self, update_mode: bool = False) -> list[str]:
        """
        Business rules, the errors are self-explandatory.
        """
        errors: list[str] = []

        if not self.course_name:
            errors.append("Der Kursname darf nicht leer sein.")

        if self.ects_points is None:
            errors.append("Die ECTS-Punkte dürfen nicht leer sein.")
        elif self.ects_points < 0:
            errors.append("Die ECTS-Punkte müssen eine positive Zahl sein.")

        if self.semester is not None:

            if self.semester < 1:
                errors.append("Das Semester muss eine positive Zahl sein.")

            if self.semester > 20:
                errors.append(
                    "Das Semester scheint zu hoch zu sein. Bitte überprüfen Sie die Eingabe."
                )

        if not self.study_id:
            errors.append("study_id darf nicht leer sein.")
        else:
            from Study import Study
            related_study = self.get_related_entity(Study)
            if not related_study:
                errors.append(
                    "Ungültige Studienzuordnung. Kein Studium mit der angegebenen ID gefunden."
                )
        grades = self.get_related_entities(Grade)
        if len(grades) == 0 and self.finished_course == True:
            errors.append("Kurs kann nicht abgeschlossen werden, da noch keine Note eingetragen wurde.")

        if not update_mode and self.study_id and self.semester is not None:

            courses_in_same_study = self._database.get_data(
                Course,
                where_matches_name="study_id",
                where_matches_value=self.study_id
            )

            for course in courses_in_same_study:
                if course.id != self.id and course.semester == self.semester and course.course_name == self.course_name:
                    errors.append(
                        f"Der Kurs existiert bereits"
                    )
                    break

        return errors