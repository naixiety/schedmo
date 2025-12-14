#services/schedule_service.py
from repositories.schedule_repo import ScheduleRepo
from models.schedule_entry import ScheduleEntry
from utils.time_parser import TimeParser
from typing import List
import json

class ScheduleService:
    START_HOUR = 7
    END_HOUR = 21

    def __init__(self):
        self.repo = ScheduleRepo()

    def load(self) -> List[ScheduleEntry]:
        return self.repo.get_all()

    def add(self, existing: List[ScheduleEntry], new_entry: ScheduleEntry) -> bool:

        # Check for conflicts
        if self.has_conflict(existing, new_entry):
            return False

        # Save the new entry in the repository
        self.repo.add(new_entry)
        return True

    def remove(self, entry_id: int) -> bool:
        return self.repo.delete(entry_id)

    def clear(self):
        self.repo.clear_all()

    def has_conflict(self, existing: List[ScheduleEntry], new_entry: ScheduleEntry) -> bool:
        new_days = new_entry.days
        new_start = TimeParser.parse_time(new_entry.time_start)
        new_end = TimeParser.parse_time(new_entry.time_end)

        for existing_entry in existing:
            # 1) Same subject code
            if existing_entry.code == new_entry.code:
                return True

            existing_days = existing_entry.days
            existing_start = TimeParser.parse_time(existing_entry.time_start)
            existing_end = TimeParser.parse_time(existing_entry.time_end)

            # 2) Overlapping days AND overlapping times
            if any(day in new_days for day in existing_days) and new_start < existing_end and existing_start < new_end:
                return True

        # 3) Three consecutive schedules condition
        for day in new_days:
            # Gather all schedules for this specific day
            schedules_on_day = [
                entry for entry in existing
                if day in entry.days and entry != new_entry
            ]
            # Sort schedules by starting time
            schedules_on_day.sort(key=lambda entry: TimeParser.parse_time(entry.time_start))

            # Include the new schedule in the list for checking
            schedules_on_day.append(new_entry)
            schedules_on_day.sort(key=lambda entry: TimeParser.parse_time(entry.time_start))

            # Check if there are three consecutive schedules
            consecutive_count = 1
            for i in range(len(schedules_on_day) - 1):
                current_end = TimeParser.parse_time(schedules_on_day[i].time_end)
                next_start = TimeParser.parse_time(schedules_on_day[i + 1].time_start)

                # If the current schedule ends when the next one starts or overlaps, count as consecutive
                if current_end >= next_start:
                    consecutive_count += 1
                    if consecutive_count >= 3:
                        return True
                else:
                    consecutive_count = 1  # Reset the count if there's a gap

        # If no conflicts
        return False

    def export_json(self, entries: List[ScheduleEntry], path: str):
        if not entries:
            raise ValueError("No schedule entries to export. Please add entries before exporting.")
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump([entry.__dict__ for entry in entries], f, indent=2)

        except Exception as e:
            raise RuntimeError(f"Failed to export schedule: {e}")

    def import_json(self, path: str) -> List[ScheduleEntry]:
        """
        Imports schedule entries from a JSON file, replacing all existing entries.
        """
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        entries = [ScheduleEntry(**entry_data) for entry_data in data]

        self.repo.clear_all()  # Clear old entries
        for entry in entries:
            self.repo.add(entry)  # Add each imported entry back to the repository

        return entries