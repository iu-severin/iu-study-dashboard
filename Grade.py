import uuid
from typing import Optional
from StoredEntity import StoredEntity


class Grade(StoredEntity):
    """
    A grade which has been achieved in a course
    """
    def __init__(
        self,
        database,
        id: Optional[uuid.UUID] = None,
        grade_name: Optional[str] = None,
        grade_value: Optional[float] = None,
        course_id: Optional[str] = None,
        trial_number: int = 1
    ):
        """
        database: Database instance
        id: The id of the Grade
        grade_name: For info porpuses
        grade_value: The vlaue of the grade (1-5)
        course_id: The id of the course to which the Grade belongs
        trial_number: The trial_number of the grade (first, second or third attempt
        """
        self.grade_name = grade_name
        self.grade_value = grade_value
        self.course_id = course_id
        self.trial_number = trial_number

        super().__init__(
            database=database,
            id=id,
            relationships={
            }
        )

 
    def get_entity_errors(self, update_mode: bool = False) -> list[str]:
        """
        Business rules, the errors are self-explandatory.
        """
        errors: list[str] = []

        if not self.grade_name:
            errors.append("Der Name der Note darf nicht leer sein.")

        if self.grade_value is None:
            errors.append("Der Wert der Note darf nicht leer sein.")
        elif not isinstance(self.grade_value, (int, float)):
            errors.append("Der Wert der Note muss eine Zahl sein.")
        elif not (1.0 <= float(self.grade_value) <= 5.0):
            errors.append(
                "Der Wert der Note muss zwischen 1.0 und 5.0 liegen."
            )

        if not self.course_id:
            errors.append("Die Note muss einem Kurs zugeordnet sein.")
            return errors
        from Course import Course
        course = self.get_related_entity(Course)

        if not course:
            errors.append(f"Kurs nicht gefunden: {self.course_id}")
            return errors

        if course.finished_course:
            errors.append(
                "Kurs bereits abgeschlossen. Es können keine Noten mehr bearbeitet werden."
            )

        existing_grades = course.get_grades()
        grades_with_same_trial_number = [c for c in existing_grades if c.trial_number == self.trial_number and c.id != self.id]
        if len(grades_with_same_trial_number)>0:
            errors.append("Achtung, zu diesem Prüfungsversuch wurde bereits eine Note eingetragen.")
        other_grades = [g for g in existing_grades if g.id != self.id]

        if not update_mode and len(other_grades) >= 3:
            errors.append(
                "Es sind maximal 3 Prüfungsversuche pro Kurs erlaubt."
            )

        if self.trial_number < 1:
            errors.append("Die Versuchnummer muss mindestens 1 sein.")

        return errors