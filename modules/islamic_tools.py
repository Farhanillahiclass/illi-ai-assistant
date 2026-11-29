"""Illi Islamic Tools — Salah helpers & daily reminders"""

from datetime import datetime


class IslamicTools:
    def __init__(self, city: str = "Karachi"):
        self.city = city
        # Placeholder — replace with real calculation library later
        self.default_times = {
            "Fajr": "05:12",
            "Dhuhr": "12:18",
            "Asr": "15:45",
            "Maghrib": "18:22",
            "Isha": "19:45"
        }

    def get_salah_times(self) -> dict:
        return self.default_times

    def next_salah(self) -> str:
        now = datetime.now().strftime("%H:%M")
        for name, time in self.default_times.items():
            if time > now:
                return f"Next Salah: {name} at {time}"
        return "Isha completed. Next is Fajr InshaAllah."

    def daily_reminder(self) -> str:
        reminders = [
            "Remember Allah in all conditions — Alhamdulillah.",
            "Guard your Salah — it is the coolness of the eyes.",
            "A good deed is never lost with Allah.",
            "Seek knowledge from the cradle to the grave.",
            "The best among you are those who have the best manners."
        ]
        return reminders[datetime.now().day % len(reminders)]

    def greeting_with_dua(self) -> str:
        return "Assalam o Alaikum! May Allah bless your day with barakah."
