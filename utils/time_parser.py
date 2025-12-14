import re
from datetime import datetime
from typing import List, Tuple

# due to time constraints i sought for help from PyCharm AI Assistant :>

class TimeParser:
    @staticmethod
    def parse_daytime(daytime_str: str) -> Tuple[List[str], str, str]:
        """
        Parses the `daytime` string and separates it into `days`, `time_start`, and `time_end`.

        Example Input: "MWTHF 12:00NN - 3:30PM"
        Output: (['M', 'W', 'TH', 'F'], "12:00PM", "3:30PM")
        """
        # Match groups: days + start time + end time
        match = re.match(r"([MTWFSUTH]+)\s+(\d{1,2}:\d{2}(AM|PM|NN|MN)?)\s*-\s*(\d{1,2}:\d{2}(AM|PM|NN|MN)?)",
                         daytime_str)
        if not match:
            raise ValueError(f"Invalid daytime format: '{daytime_str}'")

        days_str, time_start, time_end = match.group(1), match.group(2), match.group(4)

        # Normalize times (handle NN/MN)
        time_start = TimeParser.normalize_time_format(time_start)
        time_end = TimeParser.normalize_time_format(time_end)

        # Parse days into a proper list
        days = TimeParser.parse_days(days_str)

        return days, time_start, time_end

    @staticmethod
    def normalize_time_format(time_str: str) -> str:
        """
        Normalizes non-standard time formats:
        - Replaces `NN` (Noon) with `PM`
        - Replaces `MN` (Midnight) with `AM`

        Example:
        Input: "12:00NN" → "12:00PM"
        Input: "12:00MN" → "12:00AM"

        :param time_str: The input time string.
        :return: A normalized time string.
        """
        if "NN" in time_str:
            return time_str.replace("NN", "PM")
        if "MN" in time_str:
            return time_str.replace("MN", "AM")
        return time_str

    @staticmethod
    def parse_time(t: str) -> float:
        """
        Converts a formatted time string (e.g., "12:00PM") to a float (e.g., 12.0).

        :param t: The time string to parse (should be normalized).
        :return: The time as a float (hours + minutes/60).
        """
        dt = datetime.strptime(t, "%I:%M%p")
        return dt.hour + dt.minute / 60

    @staticmethod
    def parse_days(days_str: str) -> List[str]:
        """
        Parses the days part of the `daytime` string, ensuring multi-character codes like "TH" are handled correctly.

        Example:
        Input: "MWTHFS"
        Output: ['M', 'W', 'TH', 'F', 'S']

        :param days_str: The days string (e.g., "MWTHF").
        :return: A list of valid day abbreviations.
        :raises ValueError: If invalid day codes are found.
        """
        # Define valid days, including multi-character day codes
        VALID_DAYS = {"M", "T", "W", "TH", "F", "S", "U"}

        # Parse with logic to handle multi-character "TH"
        days = []
        i = 0
        while i < len(days_str):
            # Handle two-character codes such as "TH"
            if i + 1 < len(days_str) and days_str[i:i + 2] == "TH":
                days.append("TH")
                i += 2
            else:
                day = days_str[i]
                if day not in VALID_DAYS:
                    raise ValueError(f"Invalid day code: '{day}'")
                days.append(day)
                i += 1

        return days
