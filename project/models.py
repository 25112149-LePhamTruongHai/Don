from abc import ABC, abstractmethod
from typing import List

class Person(ABC):
    def __init__(self, p_id: str, name: str, phone: str, email: str):
        self._id = p_id
        self._name = name
        self.phone = phone
        self.email = email

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def get_role(self) -> str:
        pass


class Instructor(Person):
    def __init__(self, p_id: str, name: str, phone: str, email: str, subject: str):
        super().__init__(p_id, name, phone, email)
        self.subject = subject

    def get_role(self) -> str:
        return f"Giảng viên bộ môn - {self.subject}"


class Proctor(Person):
    def __init__(self, p_id: str, name: str, phone: str, email: str, department: str):
        super().__init__(p_id, name, phone, email)
        self.department = department

    def get_role(self) -> str:
        return f"Cán bộ phòng ban - {self.department}"


class ExamSchedule:
    def __init__(self, class_code: str, subject_name: str, date: str, slot: int, room: str, student_count: int):
        self.class_code = class_code
        self.subject_name = subject_name
        self.date = date
        self.slot = slot
        self.room = room
        self.student_count = student_count
        self.assigned_proctors: List[Proctor] = []

    @property
    def required_proctors(self) -> int:
        return 2 if self.student_count >= 60 else 1

    @property
    def is_full(self) -> bool:
        return len(self.assigned_proctors) >= self.required_proctors

    def assign(self, proctor: Proctor) -> bool:
        if not self.is_full and proctor not in self.assigned_proctors:
            self.assigned_proctors.append(proctor)
            return True
        return False
