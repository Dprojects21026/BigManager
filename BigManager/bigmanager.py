from __future__ import annotations
from types import FunctionType
function = FunctionType
from pathlib import Path
from .assets import printm
from kivy.uix.screenmanager import ScreenManager, Screen
from .datamanager import DataManager
from kivy.uix.widget import Widget

class BigManager(ScreenManager):
    class DataManager(DataManager):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self._not_deletable_items: list[dict[str,str]] = []
            self._types:dict[str, tuple[type]] = {}

        def add_not_deletable_item(self, item: dict[str, str], **kwargs):
            value_types = kwargs.pop("value_types", None)
            if value_types is None or not isinstance(value_types, (list, tuple)):
                value_types = [dict]
            if isinstance(value_types, list):
                value_types = tuple(value_types)
            value_types:tuple[type]
            if not isinstance(item, dict):
                raise DataManager.Exception("Item must be a dict contains string as key and str as value.")
            item: dict[str,str]
            key=item.get("key")
            path=item.get("path", '')
            key:str
            path:str
            self._not_deletable_items.append({"key": key, "path": path})
            self._types[str({"key": key, "path": path})] = value_types

        def remove_not_deletable_item(self, item: dict[str, str]):
            if not isinstance(item, dict):
                raise DataManager.Exception("Item must be a dict contains string as key and str as value.")
            item: dict[str,str]
            key=item.get("key")
            path=item.get("path", '')
            key:str
            path:str
            self._not_deletable_items.remove({"key": key, "path": path})
            self._types.pop(str({"key": key, "path": path}))

        def clear_not_deletable_items(self):
            self._not_deletable_items = []

        def save(self, key, value, *more_data, **kwargs):
            path = kwargs.get("path", '')
            if {"key": key, "path": path} in self._not_deletable_items:
                if not isinstance(value, self._types.get(str({"key": key, "path": path}), dict)):
                    raise DataManager.Exception.Save(
                        f"Value must be a {self._types.get(str({"key": key, "path": path}), dict)}.(",
                        {"key": key, "path": path}, ')')

            for item in more_data:
                if isinstance(item, dict):
                    if {"key":item.get("key"), "path":path} in self._not_deletable_items:
                        if not isinstance(item.get("value"), self._types.get(str({"key": key, "path": path}), dict)):
                            raise DataManager.Exception.Save(f"Value must be a {self._types.get(str({"key": key, "path": path}), dict)}.(",{"key":item.get("key"), "path":path},')')
            super().save(key, value, *more_data, **kwargs)

        def set(self, value, **kwargs):
            if {"key":kwargs.get("key"), "path":kwargs.get("path",'')} in self._not_deletable_items:
                if not isinstance(value, self._types.get(str({"key": kwargs.get("key"), "path": kwargs.get("path", '')}), dict)):
                    raise DataManager.Exception.Set(f"Value must be a {self._types.get(str({"key": kwargs.get("key"), "path": kwargs.get("path", '')}), dict)}.(",{"key":kwargs.get("key"), "path":kwargs.get("path", '')},')')
            super().set(value, **kwargs)

        def delete(self, **kwargs):
            key = kwargs.get("key")
            path = kwargs.get("path", '')
            if {"key":key,"path":path} in self._not_deletable_items:
                raise DataManager.Exception.Delete("This item is not deletable.")
            super().delete(**kwargs)

    class Exception(Exception):

        class Widget(Exception):
            class Add(Exception):
                pass
            class Remove(Exception):
                pass

        class Screen(Exception):
            class Add(Exception):
                pass
            class Remove(Exception):
                pass
            class Move(Exception):
                pass
            class Rename(Exception):
                pass

        class Manager(Exception):
            class Add(Exception):
                pass
            class Remove(Exception):
                pass
            class Move(Exception):
                pass
            class Rename(Exception):
                pass

        class Connections(Exception):
            class Connect(Exception):
                pass
            class Disconnect(Exception):
                pass

        class Current(Exception):
            class Screen(Exception):
                pass
            class ScreenManager(Exception):
                pass
            class BigManager(Exception):
                pass

    def __init__(self, **kwargs):
        self._name = None
        self.data = BigManager.DataManager(name="DM")
        self.name = kwargs.pop("name",None)
        self.workspace = kwargs.pop("workspace",None)
        self._connected_managers: list[BigManager] = []
        super().__init__(**kwargs)
        self._screens = []
        self._managers = []
        self._called_bigmanager: None|BigManager = None

    # ============
    #  properties
    # ============

    @property
    def name(self) -> str:
        self.name = self._name
        return self._name

    @name.setter
    def name(self, value: str | None) -> None:
        old_name = self._name
        if value is None:
            raise BigManager.Exception("Name must be a string.")
        self.data.name = self._name = value
        if value != old_name:
            printm(
                "NAME",
                f"Name set successfully.",
                old_name,"CHANGED TO", self._name,
                col= "purple",
                col1= "blue",
                col2= "green"
            )

    @property
    def workspace(self) -> Path | None:
        return self.data.workspace

    @workspace.setter
    def workspace(self, value: Path | str | None) -> None:
        self.data.workspace = value

    @property
    def get_managers(self) -> list[ScreenManager]:
        return self._managers

    @property
    def get_screens(self) -> list[Screen]:
        return self._screens

    @property
    def connections(self) -> list[dict[str, str]]:
        names = []
        for manager in self._connected_managers:
            names.append({"BigManager name": f"'{manager.name}'"})
        return names

    @property
    def connected_managers(self)-> list[BigManager]:
        return self._connected_managers

    # ===================
    #  Unavailable funcs
    # ===================

    def add_widget(self, widget: Widget, *args, **kwargs) -> None:
        raise DataManager.Exception("You cannot add widgets with this func. Use 'add_screen` or 'add_manager' instead.")
    def remove_widget(self, widget: Widget, *args, **kwargs) -> None:
        raise DataManager.Exception("You cannot remove widgets with this func. Use 'remove_screen` or 'remove_manager' instead.")
    def clear_widgets(self, children = None, *args, **kwargs) -> None:
        raise DataManager.Exception("You cannot use this func.")

    # ===============
    #  private funcs
    # ===============

    def ___add_widget(self, widget: Widget, *args, **kwargs) -> None:
        if hasattr(widget, "big_manager"):
            raise BigManager.Exception.Widget.Add("Widget already has a BigManager.")
        super().add_widget(widget, *args, **kwargs)
        self.data.save(
            key=widget.name,
            value={}
        )
        self.data.add_not_deletable_item({"key": widget.name}, value_types=[dict])
        widget.big_manager = self

    def ___remove_widget(self, widget: Widget, *args, **kwargs) -> None:
        if not hasattr(widget, "big_manager"):
            raise BigManager.Exception.Widget.Remove("Widget does not have a BigManager.")
        if widget.big_manager != self:
            raise BigManager.Exception.Widget.Remove("Widget is not a child of this BigManager.")
        super().remove_widget(widget, *args, **kwargs)
        delattr(widget, "big_manager")
        self.data.remove_not_deletable_item({"key": widget.name})
        self.data.delete(
            key=widget.name
        )

    # ==============
    #  public funcs
    # ==============

    def add_screen(self, screen: Screen, *args, **kwargs) -> None:
        if not isinstance(screen, Screen):
            raise BigManager.Exception.Screen.Add("screen must be a Screen.")
        screen.name = str(screen.name).strip()

        self._screens.append(screen)
        self.___add_widget(screen, *args, **kwargs)
        printm(
            self.name,
            "Screen added successfully.",
            "SCREEN", "ADDED", screen.name,
            col="purple",
            col1="blue",
            col2="green"
        )

    def remove_screen(self, screen: Screen, *args, **kwargs) -> None:
        if not isinstance(screen, Screen):
            raise BigManager.Exception.Screen.Remove("screen must be a Screen.")
        screen.name = str(screen.name).strip()
        self._screens.remove(screen)
        self.___remove_widget(screen, *args, **kwargs)
        printm(
            self.name,
            "Screen removed successfully.",
            "SCREEN", "REMOVED", screen.name,
            col="purple",
            col1="blue",
            col2="green"
        )

    def add_manager(self, manager: ScreenManager, *args, **kwargs) -> None:
        if not isinstance(manager, ScreenManager):
            raise BigManager.Exception.Screen.Remove("Manager must be a ScreenManager.")
        manager_name = kwargs.get("name",None)
        if manager_name is None:
            raise BigManager.Exception.Manager.Add("Manager name must be set.")
        if not isinstance(manager_name, (str, int, float)):
            raise BigManager.Exception.Manager.Add("Manager name must be a string/int or float object.")
        if not isinstance(manager_name, str):
            manager_name = str(manager_name)
        manager_name = manager_name.strip()
        manager.name = manager_name
        for _manager in self.get_managers:
            if _manager.name == manager_name:
                raise BigManager.Exception.Manager.Add(f"Manager with name '{manager_name}' already exists.")
        for screen in manager.screens:
            screen.big_manager = self
            self.data.add_not_deletable_item({"key": screen.name, "path": f"{manager.name}"}, value_types=[dict])
        self._managers.append(manager)
        manager.big_manager = self
        wrapper = Screen()
        wrapper.name = manager_name
        wrapper.inner_manager = manager
        wrapper.add_widget(manager)

        self.children.append(wrapper)
        self.___add_widget(wrapper, *args, **kwargs)
        for screen in manager.screens:
            self.data.save(
                key=screen.name,
                value={},
                path=manager.name
            )
        printm(
            self.name,
            "Manager added successfully.",
            "MANAGER", "ADDED", manager.name,
            col="purple",
            col1="blue",
            col2="green"
        )

    def remove_manager(self, manager: ScreenManager, *args, **kwargs) -> None:
        if not hasattr(manager, "big_manager"):
            raise BigManager.Exception.Manager.Remove("Manager does not have a BigManager.")
        if manager.big_manager != self:
            raise BigManager.Exception.Manager.Remove("Manager is not a child of this BigManager.")
        wrapper = Screen()
        wrapper.name = manager.name
        wrapper.inner_manager = manager
        wrapper.big_manager = self
        for screen in manager.screens:
            delattr(screen, "big_manager")
            self.data.remove_not_deletable_item({"key": screen.name, "path": f"{manager.name}"})
        delattr(manager, "big_manager")
        self.___remove_widget(wrapper, *args, **kwargs)
        printm(
            self.name,
            "Manager removed successfully.",
            "MANAGER", "REMOVED", manager.name,
            col="purple",
            col1="blue",
            col2="green"
        )

    def set_current(self, **kwargs) -> None:
        screen_name = kwargs.get("name", kwargs.get("screenname", kwargs.get("screen_name", None)))
        if screen_name is None:
            raise BigManager.Exception.Current.Screen("Screen name must be set.")
        screen_manager_name = kwargs.get("managername", kwargs.get("manager_name", kwargs.get("screenmanager_name",kwargs.get("screen_manager_name",kwargs.get("screen_managername",None)))))
        screen_big_manager_name = kwargs.get("bigmanagername", kwargs.get("bigmanager_name", None))
        if screen_big_manager_name is None or not isinstance(screen_big_manager_name, (str, int, float)):
            screen_big_manager_name = self.name
        if self._called_bigmanager is not None:
            if self._called_bigmanager.name == screen_big_manager_name:
                self._called_bigmanager.set_current(screen_name=screen_name, manager_name=screen_manager_name)
                self._called_bigmanager = None
                return
        if screen_manager_name is not None:
            if not isinstance(screen_manager_name, (str, int, float)):
                raise BigManager.Exception.Current.ScreenManager("Manager`s name must be a string/int or float object.")
            if not isinstance(screen_manager_name, str):
                screen_manager_name = str(screen_manager_name)
            screen_manager_name = screen_manager_name.strip()
        if not isinstance(screen_name, (str, int, float)):
            raise BigManager.Exception.Current.Screen("Screen name must be a string/int or float object.")
        if not isinstance(screen_name, str):
            screen_name = str(screen_name)
        if not isinstance(screen_big_manager_name, str):
            screen_big_manager_name = str(screen_big_manager_name)

        del_screen = None
        if hasattr(self.current_screen, "inner_big_manager") and not hasattr(self.current_screen, "big_manager"):
            del_screen = self.current_screen
        if screen_big_manager_name != self.name:
            for bigmanager in self._connected_managers:
                if bigmanager.name == screen_big_manager_name:
                    bigmanager._called_bigmanager = self
                    bigmanager.set_current(screen_name= screen_name, manager_name= screen_manager_name)
                    wrapper = Screen(name=f"Wrapper of: {screen_big_manager_name}")
                    wrapper.inner_big_manager = bigmanager
                    wrapper.add_widget(bigmanager)
                    super().add_widget(wrapper)
                    self.current = wrapper.name
                    return
            raise BigManager.Exception.Current.BigManager(f"BigManager with name '{screen_big_manager_name}' does not connected.")
        is_screen_set = False
        if screen_manager_name is not None:
            screenmanager_exists = False
            _manager = None
            for manager in self.get_managers:
                if manager.name == screen_manager_name:
                    _manager = manager
                    screenmanager_exists = True
            if not screenmanager_exists:
                raise BigManager.Exception.Current.ScreenManager(f"Manager with name '{screen_manager_name}' does not exist.")
            _manager:ScreenManager
            screen_exists = False
            for screen in _manager.screens:
                if screen.name == screen_name:
                    screen_exists = True
            if not screen_exists:
                raise BigManager.Exception.Current.Screen(f"Screen with name '{screen_name}' does not exist.")
            _manager.current = screen_name
            self.current = _manager.name
            is_screen_set = True

        if not is_screen_set:
            has_screen = False
            for screen in self._screens:
                if screen.name == screen_name:
                    has_screen = True
                    break
            if not has_screen:
                raise BigManager.Exception.Current.Screen(f"Screen with name '{screen_name}' does not exist.")
            self.current = screen_name
        if del_screen is not None:
            del_screen:Screen
            del_screen.remove_widget(del_screen.inner_big_manager)
            super().remove_widget(del_screen)

    def get_current_screen_data(self) -> dict:
        if hasattr(self.current_screen, "inner_big_manager") and not hasattr(self.current_screen, "big_manager"):
            return self.current_screen.inner_big_manager.get_current_screen_data()
        manager = self.current_screen.manager
        if manager == self:
            manager = None
        return_dt = self.data.get(key=self.current, path=manager)
        return_dt:dict
        return return_dt

    # ===============
    #  connect funcs
    # ===============

    def connect(self, manager: BigManager, *args, **kwargs) -> None:
        if not isinstance(manager, BigManager):
            raise BigManager.Exception.Connections.Connect("Manager must be a BigManager.")
        if self in manager._connected_managers or manager in self._connected_managers:
            raise BigManager.Exception.Connections.Connect("Managers already connected.")
        manager._connected_managers.append(self)
        self._connected_managers.append(manager)
        printm(
            self.name,
            "Connection created successfully.",
            "CONNECTION WITH", manager.name, "CREATED",
            col="purple",
            col1="blue",
            col2="green"
        )

    def disconnect(self, manager: BigManager, *args, **kwargs) -> None:
        if not isinstance(manager, BigManager):
            raise BigManager.Exception.Connections.Disconnect("Manager must be a BigManager.")
        if self not in manager._connected_managers or manager not in self._connected_managers:
            raise BigManager.Exception.Connections.Disconnect("Managers are not connected.")
        manager._connected_managers.remove(self)
        self._connected_managers.remove(manager)
        printm(
            self.name,
            "Connection deleted successfully.",
            "CONNECTION WITH", manager.name, {"item":"DEL", "color":"red"},
            col="purple",
            col1="blue",
            col2="green"
        )

    def __repr__(self) -> str:
        return f"BigManager(name='{self.name}', data= {self.data.__repr__()}, connected_managers={self.connections})"

class AdaptedScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.big_manager:BigManager
