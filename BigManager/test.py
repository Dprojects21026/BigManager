from BigManager.assets import printm
from datamanager import DataManager
from pathlib import Path
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from screenmanagers import BigManager, ScreenManager, AdaptedScreen

def datatest():
    printm(
        "TEST",
        "Starting file management test....",
        col="purple",
        col1="blue",
        col2="purple"
    )
    print()

    test_workspace = "test_workspace"
    test_workspace = Path(test_workspace).resolve()
    datamanager = DataManager(name="DataManager")

    datamanager.workspace = test_workspace
    datamanager.workspace = None
    datamanager.workspace = test_workspace

    datamanager.dump(
        {
            "users":0,
            "usernames":[]
        },
        filename= "dt"
    )

    def add_user(username:str, dt:dict, as_file:bool = False):
        dt["name"] = username
        if as_file:
            _dt = datamanager.get_file(
                filename="dt"
            )
            if _dt is None:
                return

            _dt["users"] += 1
            _dt["usernames"].append(username)

            datamanager.dump(
                data=dt,
                filename=f"user{_dt['users']}",
                path="users"
            )
            name = datamanager.get_from_file(
                filename=f"user{_dt['users']}",
                filepath="users",
                key="name"
            )
            datamanager.set_file(
                value=_dt,
                filename=f"dt",
            )
            if name in _dt["usernames"]:
                print(f"User '{name}' added successfully.")
            else:
                print("User can not be added.")
            return
        datamanager.save(
            "name",
            username,
            dt,
            path=f"users/{username}"
        )
        users = datamanager.get(key="users")
        users:dict
        if username in users.keys():
            print(f"User '{username}' added successfully.")
            print(datamanager.get(key=username, path="users"))

    add_user("Adrian",{"age":13,"has_pet":True},as_file=True)

    print(
        "User1:",
        datamanager.get_file(
            filename="user1",
            path="users"
        ),
        sep="\n"
    )

    add_user("Karen",{"age":14,"has_pet":True},as_file=True)

    print(
        "User2:",
        datamanager.get_file(
            filename="user2",
            path="users"
        ),
        sep="\n"
    )

    datamanager.set_in_file(
        filename="user1",
        filepath="users",
        key="name",
        value="Adrian"
    )

    datamanager.set_in_file(
        filename="user2",
        filepath="users",
        key="name",
        value="Alex"
    )

    print(
        "User1:",
        datamanager.get_file(
            filename="user1",
            path="users"
        ),
        sep="\n"
    )
    print(
        "User2:",
        datamanager.get_file(
            filename="user2",
            path="users"
        ),
        sep="\n"
    )

    datamanager.set_file(
        value={
            "name":"Nikita",
            "age":13,
            "has_pet":True,
            "pet":"dog"
        },
        filename="user1",
        path="users"
    )
    datamanager.set_file(
        value={
            "name":"Kate",
            "age":24,
            "has_pet":False
        },
        filename="user2",
        path="users"
    )

    print(
        "User1:",
        datamanager.get_file(
            filename="user1",
            path="users"
        ),
        sep="\n"
    )
    print(
        "User2:",
        datamanager.get_file(
            filename="user2",
            path="users"
        ),
        sep="\n"
    )

    datamanager.create_folder(
        folder_name="removing"
    )

    datamanager.move_file(
        filename="dt",
        target="removing",
    )
    datamanager.move_folder(
        folder_name="users",
        target="removing"
    )
    datamanager.clear_folder(
        folder_name="removing"
    )
    datamanager.workspace = None
    print("\n")
    printm(
        "TEST",
        "Starting own data management test...",
        col="purple",
        col1="blue",
        col2="purple"
    )
    print()

    datamanager.save("name", "Alex",{"age":13,"has_pet":True},path="users/user1")
    datamanager.save("name", "Adrian",{"age":15,"has_pet":False},path="users/user2")
    datamanager.save("pet","Salamon",path="users/user1")
    paths = DataManager._unbox_dict(datamanager.data)
    for p in paths:
        print(p)
    for k, v in datamanager.data.items():
        print(k,':',v, sep='')

    datamanager.set(key="name", value="Adrian", path="users/user1")
    datamanager.set(key="name", value="Alex", path="users/user2")
    datamanager.save(key="pet", value="Salamon", path="users/user2")
    datamanager.set(key="has_pet", value=True, path="users/user2")
    datamanager.set(key="has_pet", value=False, path="users/user1")
    datamanager.delete(key="pet", path="users/user1")

    datamanager.save(key="test_error", value=[])

    dt = datamanager.get_all_data()
    dt:dict

    for k, v in dt.items():
        print(f"'{k}': {v}")
    paths = DataManager._unbox_dict(datamanager.data)
    for p in paths:
        print(p)
    for k, v in datamanager.data.items():
        print(k,':',v, sep='')

    datamanager.clear()
datatest()
print('\n'*18)
printm(
    "TEST",
    "Starting BigManager test...",
    col="purple",
    col1="blue",
    col2="purple"
)
print()
bm = BigManager(name="BigManager")
bm1 = BigManager(name="BigManager1")

class Screen_(AdaptedScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical")
        self.go_to_screen_1 = Button(
            text="go to screen_1"
        )
        self.go_to_screen_2 = Button(
            text="go to screen_2"
        )
        self.go_to_screen_3 = Button(
            text="go to screen_3"
        )
        self.go_to_screen_4 = Button(
            text="go to screen_4"
        )
        self.go_to_screen_1.bind(on_press=self.go_to_screen_1_func)
        self.go_to_screen_2.bind(on_release=self.go_to_screen_2_func)
        self.go_to_screen_3.bind(on_release=self.go_to_screen_3_func)
        self.go_to_screen_4.bind(on_release=self.go_to_screen_4_func)

        self.layout.add_widget(Label(text="Screen_"))
        self.layout.add_widget(self.go_to_screen_1)
        self.layout.add_widget(self.go_to_screen_2)
        self.layout.add_widget(self.go_to_screen_3)
        self.layout.add_widget(self.go_to_screen_4)
        self.add_widget(self.layout)

    def go_to_screen_1_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_1", bigmanager_name="BigManager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_2_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_2", manager_name="screen_manager",
                                         bigmanager_name="BigManager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_3_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_3", bigmanager_name="BigManager1")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_4_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_4", manager_name="screen_manager",
                                         bigmanager_name="BigManager1")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

class Screen_1(AdaptedScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical")
        self.go_to_screen_2 = Button(
            text="go to screen_2"
        )
        self.go_to_screen_3 = Button(
            text="go to screen_3"
        )
        self.go_to_screen_4 = Button(
            text="go to screen_4"
        )
        self.go_to_screen_2.bind(on_release=self.go_to_screen_2_func)
        self.go_to_screen_3.bind(on_release=self.go_to_screen_3_func)
        self.go_to_screen_4.bind(on_release=self.go_to_screen_4_func)

        self.layout.add_widget(Label(text="Screen_1"))
        self.layout.add_widget(self.go_to_screen_2)
        self.layout.add_widget(self.go_to_screen_3)
        self.layout.add_widget(self.go_to_screen_4)
        self.add_widget(self.layout)


    def go_to_screen_1_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_1")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_2_func(self, *args):
        _ = self.big_manager.get_current_screen_data()
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_2", manager_name="screen_manager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)
        print(_)

    def go_to_screen_3_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_3", bigmanager_name="BigManager1")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_4_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_4", manager_name="screen_manager", bigmanager_name="BigManager1")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)


class Screen_2(AdaptedScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical")
        self.go_to_screen_1 = Button(
            text="go to screen_1"
        )
        self.go_to_screen_3 = Button(
            text="go to screen_3"
        )
        self.go_to_screen_4 = Button(
            text="go to screen_4"
        )
        self.go_to_screen_1.bind(on_press=self.go_to_screen_1_func)
        self.go_to_screen_3.bind(on_release=self.go_to_screen_3_func)
        self.go_to_screen_4.bind(on_release=self.go_to_screen_4_func)

        self.layout.add_widget(Label(text="Screen_2"))
        self.layout.add_widget(self.go_to_screen_1)
        self.layout.add_widget(self.go_to_screen_3)
        self.layout.add_widget(self.go_to_screen_4)
        self.add_widget(self.layout)

    def go_to_screen_1_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_1")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_2_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_2", manager_name="screen_manager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_3_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_3", bigmanager_name="BigManager1")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_4_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_4", manager_name="screen_manager", bigmanager_name="BigManager1")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

class Screen_3(AdaptedScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical")
        self.go_to_screen_1 = Button(
            text="go to screen_1"
        )
        self.go_to_screen_2 = Button(
            text="go to screen_2"
        )
        self.go_to_screen_4 = Button(
            text="go to screen_4"
        )
        self.go_to_screen_1.bind(on_press=self.go_to_screen_1_func)
        self.go_to_screen_2.bind(on_release=self.go_to_screen_2_func)
        self.go_to_screen_4.bind(on_release=self.go_to_screen_4_func)

        self.layout.add_widget(Label(text="Screen_3"))
        self.layout.add_widget(self.go_to_screen_1)
        self.layout.add_widget(self.go_to_screen_2)
        self.layout.add_widget(self.go_to_screen_4)
        self.add_widget(self.layout)

    def go_to_screen_1_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_1", bigmanager_name="BigManager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_2_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_2", manager_name="screen_manager", bigmanager_name="BigManager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_3_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_3")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_4_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_4", manager_name="screen_manager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

class Screen_4(AdaptedScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = BoxLayout(orientation="vertical")
        self.go_to_screen_1 = Button(
            text="go to screen_1"
        )
        self.go_to_screen_2 = Button(
            text="go to screen_2"
        )
        self.go_to_screen_3 = Button(
            text="go to screen_3"
        )
        self.go_to_screen_1.bind(on_press=self.go_to_screen_1_func)
        self.go_to_screen_2.bind(on_release=self.go_to_screen_2_func)
        self.go_to_screen_3.bind(on_release=self.go_to_screen_3_func)

        self.layout.add_widget(Label(text="Screen_4"))
        self.layout.add_widget(self.go_to_screen_1)
        self.layout.add_widget(self.go_to_screen_2)
        self.layout.add_widget(self.go_to_screen_3)
        self.add_widget(self.layout)

    def go_to_screen_1_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_1", bigmanager_name="BigManager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_2_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_2", manager_name="screen_manager",
                                         bigmanager_name="BigManager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

    def go_to_screen_3_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_3")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)


    def go_to_screen_4_func(self, *args):
        if isinstance(self.big_manager, BigManager):
            self.big_manager.set_current(screen_name="screen_4", manager_name="screen_manager")
        print("bm:",bm._called_bigmanager)
        print("bm1:", bm1._called_bigmanager)

screenmanager = ScreenManager()
screenmanager1 = ScreenManager()
screenmanager1.add_widget(Screen_4(name= "screen_4"))
bm1.add_manager(screenmanager1, name="screen_manager")
bm1.add_screen(Screen_3(name= "screen_3"))
screenmanager.add_widget(Screen_2(name="screen_2"))
bm.add_screen(Screen_1(name= "screen_1"))
bm.add_manager(screenmanager, name="screen_manager")
bm.data.save(
    key="name",
    value="Adrian",
    path="screen_1/users/user1"
)
bm.data.save(
    key="userdata",
    value={"pet":"cat", "age":15},
    path="screen_1/users/user1"
)
for k, v in bm.data.get_all_data().items():
    print(f"'{k}': {v}")
print("bm_children=",bm.children)
bm.connect(bm1)
print(bm.connections)
print(bm1.connections)
print(bm)
print(bm1)
print(bm.connected_managers)
print(bm1.connected_managers)
print(bm.data.data)
print("bm.children:", bm.children)
print("bm.screens:", bm.screens)
print("bm.current:", bm.current)

print("screen_manager.children:", screenmanager.children)
print("screen_manager.screens:", screenmanager.screens)
class TestApp(App):
    def build(self):
        return bm
TestApp().run()