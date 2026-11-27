from container import Container

class Logger:
    def __init__(self):
        self.logs = []
    def log(self, msg):
        self.logs.append(msg)
        print("[LOG]", msg)

class Database:
    def __init__(self):
        self.connected = True

class UserService:
    def __init__(self, logger, db):
        self.logger = logger
        self.db = db
    def create_user(self, name):
        self.logger.log(f"Создаём пользователя {name}")
        return {"name": name}

c = Container()

c.register_singleton("logger", lambda cnt: Logger())
c.register_scoped("db", lambda cnt: Database())
c.register_transient("user_service", lambda cnt: UserService(cnt.get("logger"), cnt.get("db")))

c.begin_scope()

service1 = c.get("user_service")
service2 = c.get("user_service")

service1.create_user("Алиса")
service2.create_user("Боб")

print("UserService transient?  ", service1 is not service2)
print("Logger singleton?      ", c.get("logger") is c.get("logger"))
print("DB scoped (один scope)?", c.get("db") is c.get("db"))

c.end_scope()

c.begin_scope()
print("DB новый scope?        ", c.get("db") is not service1.db)
c.end_scope()