import sqlite3
class Database:
    def __init__(self, db_file):
        self.connection = sqlite3.connect(db_file)
        self.cursor = self.connection.cursor()

    def user_exists(self, user_id):
        with self.connection:
            result = self.cursor.execute("SELECT * FROM `users` WHERE `user_id` = ?", (user_id,)).fetchmany(1)
            return bool(len(result))

    def add_user(self, user_id, user_name, clas):
        with self.connection:
            return self.cursor.execute("INSERT INTO `users` (`user_id`, `user_name`, `clas`) VALUES (?,?,?)", (user_id, user_name, clas))

    def new_schedule(self, clas, name, date, time, locate, person):
        with self.connection:
            return self.cursor.execute("INSERT INTO `schedule` (`clas`, `name`, `date`, `time`, `locate`, `person`) VALUES (?,?,?,?,?,?)", (clas, name, date, time, locate, person))

    def check_schedule(self, date, clas):
        with self.connection:
            schedules = self.cursor.execute("SELECT * FROM `schedule` WHERE `date` = ? AND `clas` = ? ORDER BY `time`", (date, clas,)).fetchall()
            return schedules

    def select_all_id(self):
        with self.connection:
            all_id = self.cursor.execute("SELECT `user_id` FROM `users` WHERE `active` = 1").fetchall()
            return all_id

    def get_user_clas(self, user_id):
        with self.connection:
            clas = self.cursor.execute("SELECT `clas` FROM `users` WHERE `user_id` = ?", (user_id,)).fetchall()
            return clas

    def select_user_id_role(self, user_id):
        with self.connection:
            role = self.cursor.execute("SELECT `role` FROM `users` WHERE `user_id` = ?", (user_id,))
            return role

    def del_user(self, user_id):
        with self.connection:
            return self.cursor.execute("DELETE FROM `users` WHERE `user_id` = ?",(user_id,))
