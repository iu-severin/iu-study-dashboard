from StoredEntity import StoredEntity
from typing import Optional
import uuid


class Topic(StoredEntity):
    """
    Represents a topic belonging to a course
    """
    def __init__(
        self,
        database,
        topic_name: str = "",
        description: str = "",
        course_id: Optional[str] = None,
        id: Optional[uuid.UUID] = None,
        completed: bool = False
    ):
        """
        database: A database instance
        topic_name: Name of the topic
        description: Description of the topic
        course_id: Id of the course to which this topic belongs
        id: The id of the topic
        completed: If the topic has been completed
        """
        self.topic_name = topic_name
        self.description = description
        self.course_id = course_id
        self.completed = completed

        # Basisklasse initialisieren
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

        if not self.topic_name:
            errors.append("Themenname darf nicht leer sein.")

        if not self.course_id:
            errors.append("course_id darf nicht leer sein.")
            return errors  
        from Course import Course
        related_course = self.get_related_entity(Course)
        if not related_course:
            errors.append(
                f"Es existiert kein Kurs mit der id {self.course_id}."
            )

        existing_topics = self._database.get_data(
            "Topic",
            where_matches_name="course_id",
            where_matches_value=self.course_id
        )

        for topic in existing_topics:
            if topic.id != self.id and topic.topic_name == self.topic_name:
                errors.append(
                    "Es existiert bereits ein Thema mit diesem Namen im selben Kurs."
                )
                break

        return errors