#services/course_service.py
from repositories.course_repo import CourseRepo
from models.course import Course

class CourseService:
    def __init__(self):
        self.repo = CourseRepo()

    def add_course(self, code, subject, units, section, days, time_start, time_end, room, instructor) -> int:
        course = Course(
            id=None,
            code=code.strip(),
            subject=subject.strip(),
            units=int(units),
            section=section.strip(),
            days=days if isinstance(days, list) else [],
            time_start=time_start.strip(),
            time_end=time_end.strip(),
            room=room.strip(),
            instructor=instructor.strip(),
        )
        return self.repo.add(course)

    def update_course(self, course_id: int, updated_data: dict):
        self.repo.update_course(course_id, updated_data)

    def get_all(self):
        return self.repo.get_all()

    def get_unique_subjects(self):
        return self.repo.get_unique_subjects()

    def delete_course(self, course_id):
        self.repo.delete(course_id)

    def delete_all(self):
        self.repo.delete_all()

    def auto_add_from_text(self, raw_text: str):
        def normalize_time_string(time: str) -> str:
            """
            Normalize time strings like '12NN' or '12:00NN' to valid formats such as '12:00PM'.
            Also handles '12MN' or '12:00MN' to '12:00AM'.
            """
            time = time.strip().upper()  # Normalize case
            if "NN" in time:  # Replace 'NN' with 'PM' for noon
                return time.replace("NN", "PM")
            elif "MN" in time:  # Replace 'MN' with 'AM' for midnight
                return time.replace("MN", "AM")
            return time  # Return the original time if no normalization is needed

        def parse_days(days_raw: str) -> list:
            """
            Normalize raw day abbreviations into a list of standard day codes.
            For example:
            - "MON" -> ["M"]
            - "MW" -> ["M", "W"]
            - "TTH" -> ["T", "TH"]
            - "FSA" -> ["F", "S"]
            """
            day_mapping = {
                "MON": "M", "TUE": "T", "WED": "W", "THU": "TH", "FRI": "F", "SAT": "S",
                "SUN": "SU"
            }

            # Check full day names first
            days_raw = days_raw.upper()  # Case insensitive
            for full_day, short_day in day_mapping.items():
                days_raw = days_raw.replace(full_day, short_day)

            # Handle compound days without delimiters (e.g., MW, TTH, FSA)
            result = []
            i = 0
            while i < len(days_raw):
                # Check for 2-character day codes (e.g., TH, SU)
                if i + 1 < len(days_raw) and days_raw[i:i + 2] in day_mapping.values():
                    result.append(days_raw[i:i + 2])  # Add "TH", "SU", etc.
                    i += 2
                else:
                    result.append(days_raw[i])  # Add single-character day codes (M, T, W, F, S)
                    i += 1

            return result

        lines = [line.strip() for line in (raw_text or "").splitlines() if line.strip()]
        added_ids = []

        for line in lines:
            # Split the line by tab characters
            parts = line.split("\t")
            if len(parts) < 7:  # Ensure the line has enough columns
                continue

            try:
                # Parse fields based on the format
                code = parts[0].strip()
                subject = parts[1].strip()
                units = int(parts[2].strip())  # Convert units to integer
                section = parts[3].strip()

                # Parse day and time
                day_time = parts[4].strip().split(" ", 1)
                days = parse_days(day_time[0])  # Use the updated parsing function
                time_range = day_time[1].split("-")  # Split time range (e.g., "12NN - 01:30PM")
                time_start = normalize_time_string(time_range[0].strip())  # Normalize start time
                time_end = normalize_time_string(time_range[1].strip())  # Normalize end time

                # Parse room and instructor
                room = parts[5].strip()
                instructor = parts[6].strip()

                # Add course to the database
                new_id = self.add_course(
                    code=code,
                    subject=subject,
                    units=units,
                    section=section,
                    days=days,
                    time_start=time_start,
                    time_end=time_end,
                    room=room,
                    instructor=instructor,
                )
                added_ids.append(new_id)
            except Exception as e:
                # Skip invalid lines, optionally print/log error for debugging
                print(f"Failed to parse line: {line} | Error: {e}")
                continue

        return added_ids

    def close(self):
        pass
