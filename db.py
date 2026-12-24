import sqlite3


class Database:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file, check_same_thread=False)
        self.cursor = self.connection.cursor()

    def user_exists(self, user_id):
        """Пользователь активен (есть в рассылке)."""
        with self.connection:
            result = self.cursor.execute(
                "SELECT 1 FROM `users` WHERE `user_id` = ? AND `active` = 1",
                (user_id,),
            ).fetchmany(1)
            return bool(result)

    def add_user(self, user_id, user_name, clas):
        """Зарегистрировать пользователя. role по умолчанию 0 (не админ)."""
        with self.connection:
            updated = self.cursor.execute(
                "UPDATE `users` SET `user_name` = ?, `clas` = ?, `active` = 1 "
                "WHERE `user_id` = ?",
                (user_name, clas, user_id),
            ).rowcount
            if not updated:
                self.cursor.execute(
                    "INSERT INTO `users` (`user_id`, `user_name`, `clas`, `role`) "
                    "VALUES (?, ?, ?, 0)",
                    (user_id, user_name, clas),
                )

    def new_schedule(self, clas, name, date, time, locate, person):
        with self.connection:
            return self.cursor.execute(
                "INSERT INTO `schedule` (`clas`, `name`, `date`, `time`, `locate`, `person`) "
                "VALUES (?,?,?,?,?,?)",
                (clas, name, date, time, locate, person),
            )

    def check_schedule(self, date, clas):
        # колонка date хранит текст ГОД-МЕСЯЦ-ЧИСЛО
        if hasattr(date, "isoformat"):
            date = date.isoformat()
        with self.connection:
            schedules = self.cursor.execute(
                "SELECT * FROM `schedule` WHERE `date` = ? AND `clas` = ? ORDER BY `time`",
                (date, str(clas)),
            ).fetchall()
            return schedules

    def select_all_id(self):
        with self.connection:
            all_id = self.cursor.execute(
                "SELECT `user_id` FROM `users` WHERE `active` = 1"
            ).fetchall()
            return all_id

    def get_user_clas(self, user_id):
        with self.connection:
            clas = self.cursor.execute(
                "SELECT `clas` FROM `users` WHERE `user_id` = ? AND `active` = 1",
                (user_id,),
            ).fetchall()
            return clas

    def select_user_id_role(self, user_id):
        with self.connection:
            role = self.cursor.execute(
                "SELECT `role` FROM `users` WHERE `user_id` = ? AND `active` = 1",
                (user_id,),
            ).fetchall()
            return role

    def del_user(self, user_id):
        """Отключить пользователя от рассылки (мягкое удаление)."""
        with self.connection:
            return self.cursor.execute(
                "UPDATE `users` SET `active` = 0 WHERE `user_id` = ?",
                (user_id,),
            )
