class Container:

    def __init__(self):

        self._recipes = {}

        self._singletons = {}

        self._scoped = {}

    def register_singleton(self, name, factory):
        self._recipes[name] = (factory, "singleton")

    def register_transient(self, name, factory):
        self._recipes[name] = (factory, "transient")

    def register_scoped(self, name, factory):
        self._recipes[name] = (factory, "scoped")


    def get(self, name):
        if name not in self._recipes:
            raise KeyError(f"Объект '{name}' не зарегистрирован")

        factory, lifetime = self._recipes[name]

        if lifetime == "singleton":
            if name not in self._singletons:
                self._singletons[name] = factory(self)
            return self._singletons[name]

        if lifetime == "scoped":
            if name not in self._scoped:
                self._scoped[name] = factory(self)
            return self._scoped[name]

        return factory(self)

    def begin_scope(self):
        self._scoped.clear()

    def end_scope(self):
        self._scoped.clear()