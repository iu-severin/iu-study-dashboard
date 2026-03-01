import uuid
from typing import Optional
from StoredEntity import StoredEntity
from Course import Course

class Study(StoredEntity):

    def __init__(
        self,
        database,
        id: Optional[uuid.UUID] = None,
        study_name: Optional[str] = None,
        required_ects_points: Optional[int] = None
    ):
        # Fachliche Attribute
        self.study_name = study_name
        self.required_ects_points = required_ects_points

        # Relationship definieren
        super().__init__(
            database=database,
            id=id,
            relationships={
                Course: "study_id"
            }
        )

    # ----------------------------------
    # Beziehungen
    # ----------------------------------
    def get_courses(self) -> list[Course]:
        return self.get_related_entities(Course)

    # ----------------------------------
    # Fachliche Berechnungen
    # ----------------------------------
    def get_average_grade(self) -> Optional[float]:
        courses = self.get_courses()

        grades: list[float] = []

        for course in courses:
            newest_grade = course.get_newest_grade()
            if newest_grade and newest_grade.grade_value is not None:
                grades.append(float(newest_grade.grade_value))

        if not grades:
            return None

        return sum(grades) / len(grades)

    # ----------------------------------
    # Validierung
    # ----------------------------------
    def get_entity_errors(self, update_mode: bool = False) -> list[str]:

        errors: list[str] = []

        if not self.study_name:
            errors.append("Der Name des Studiums darf nicht leer sein.")
        elif len(self.study_name) > 100:
            errors.append(
                "Der Name des Studiums darf nicht länger als 100 Zeichen sein."
            )

        if self.required_ects_points is None:
            errors.append(
                "Bitte ECTS-Punkte für das Studium angeben."
            )
        elif not isinstance(self.required_ects_points, int):
            errors.append(
                "ECTS-Punkte müssen eine ganze Zahl sein."
            )
        elif not (0 <= self.required_ects_points <= 300):
            errors.append(
                "ECTS-Punkte müssen zwischen 0 und 300 liegen."
            )

        return errors