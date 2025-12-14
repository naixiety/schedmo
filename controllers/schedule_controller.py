#controllers/Schedule_Controller.py
from services.schedule_service import ScheduleService
from models.schedule_entry import ScheduleEntry

class ScheduleController:
    def __init__(self):
        self.service = ScheduleService()
        self.entries = self.service.load()

    def get_all(self):
        return self.entries

    def add_entry(self, entry_data) -> bool:
        new_entry = ScheduleEntry(**entry_data)

        # Check for conflicts, add on success
        if self.service.add(self.entries, new_entry):
            self.entries.append(new_entry)
            return True
        return False

    def remove_entry(self, entry_id: int) -> bool:
        if self.service.remove(entry_id):
            self.entries = [entry for entry in self.entries if entry.id != entry_id]
            return True
        return False

    def clear(self):
        self.service.clear()
        self.entries.clear()

    def export_to_json(self, path: str):
        self.service.export_json(self.entries, path)

    def import_schedule_from_json(self, path: str):
        self.entries = self.service.import_json(path)