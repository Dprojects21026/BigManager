from typing import Any
from BigManager.assets import *
import json
from pathlib import Path

class DataManager:
    class Exception(Exception):
        class KeyNotFound(Exception):
            pass
        class Save(Exception):
            pass
        class Get(Exception):
            pass
        class Delete(Exception):
            pass
        class Clear(Exception):
            pass
        class Set(Exception):
            pass
        class Find(Exception):
            pass
        class File(Exception):
            class Delete(Exception):
                pass
            class Dump(Exception):
                pass
            class Add(Exception):
                pass
            class Edit(Exception):
                pass
            class Get(Exception):
                pass
            class Find(Exception):
                pass
            class Move(Exception):
                pass
        class WorkSpace(Exception):
            pass
        class Folder(Exception):
            class Create(Exception):
                pass
            class Delete(Exception):
                pass
            class Move(Exception):
                pass
            class GetFiles(Exception):
                pass
            class Clear(Exception):
                pass

    def __init__(self, **kwargs):
        self._data = {}
        self._name = None
        self._workspace = None
        self._leave_workspace_after_deleting = False
        self.name = kwargs.get("name",None)
        self.workspace = kwargs.get("workspace",None)
        self.leave_workspace_after_deleting = kwargs.get("leave_workspace_after_deleting", False)

    # ---------------
    # Properties funcs
    # ---------------

    @property
    def name(self) -> str:
        self.name = self._name
        return self._name
    @name.setter
    def name(self, value) -> None:
        old_name = self._name
        if value is None:
            raise DataManager.Exception("Name must be set.")
        if not isinstance(value, str):
            printm(
                type_= "INFO",
                msg= "Name is not a string, converting....",
            )
        value = value.strip()
        if not value:
            raise DataManager.Exception("Name can not be empty.")
        self._name = str(value)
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
    def leave_workspace_after_deleting(self):
        return self._leave_workspace_after_deleting

    @leave_workspace_after_deleting.setter
    def leave_workspace_after_deleting(self, value):
        if not isinstance(value, bool):
            return
        self._leave_workspace_after_deleting = value

    @property
    def workspace(self)-> Path | None:
        return self._workspace

    @workspace.setter
    def workspace(self, _workspace) -> None:
        _workspace_str = None
        if not isinstance(_workspace, (str, Path)):
            _workspace = None
        elif isinstance(_workspace, Path):
            _workspace_str = _workspace.__repr__()
        elif isinstance(_workspace, str):
            _workspace_str = _workspace

        if _workspace is not None and _workspace_str is not None:
            _workspace_str = _workspace_str.strip()
            if not _workspace_str:
                _workspace = None
        if _workspace is None:
            if self._workspace is None:
                return
            if self._workspace is not None and not self.leave_workspace_after_deleting:
                self._workspace = Path(self._workspace)
                for path in self._workspace.rglob("*"):
                    if path.is_dir():
                        self.clear_folder(foldername=path.name)
                        self.delete_folder(folder_name=path.name)
                        continue
                    elif path.is_file():
                        self.delete_file(filename=path.stem)

                self._workspace.rmdir()

            self._workspace = None
            printm(
                self.name,
                "Workspace removed successfully.",
                col="purple",
                col1="blue",
                col2="green"
            )
            return

        if not isinstance(_workspace, (str, Path)):
            raise TypeError("workspace must be a str or Path or None.")

        if isinstance(_workspace, str):
            _workspace = _workspace.strip()

        _workspace = Path(_workspace).expanduser().resolve()
        _workspace.mkdir(parents=True, exist_ok=True)
        if not _workspace.is_dir():
            raise DataManager.Exception.WorkSpace("Workspace must be a directory.")

        self._workspace = _workspace
        printm(
            self.name,
            "Workspace set successfully.",
            "WORKSPACE", "SET", self._workspace,
            col="purple",
            col1="blue",
            col2="green"
        )

    @property
    def data(self)-> dict:
        return self._data
    @data.setter
    def data(self, _data: dict) -> None:
        if not isinstance(_data, dict):
            raise TypeError("data must be a dict.")
        self._data = _data

    #---------------
    # Private funcs
    #---------------

    def _resolve_workspace_path(self, path: str | Path | None= "", **kwargs) -> Path:
        error_type = kwargs.get("error_type",DataManager.Exception.WorkSpace)

        if path is None:
            path = ''

        if self._workspace is None:
            raise error_type("Workspace must be set.")

        if not isinstance(path, (str, Path)):
            raise error_type("Path must be a string or Path.")

        path = Path(path).expanduser()

        if path.is_absolute():
            resolved_path = path.resolve()
        else:
            resolved_path = (self._workspace / path).resolve()

        if not resolved_path.is_relative_to(self._workspace):
            raise error_type("Path cannot be outside the workspace.")

        return resolved_path

    @staticmethod
    def _normalize_json_filename(filename: str | None, **kwargs) -> str:
        error_type= kwargs.get("error_type", DataManager.Exception.File.Get)

        if filename is None:
            filename = ''

        if not isinstance(filename, str):
            raise error_type("Filename must be a string.")

        filename = filename.strip()

        if not filename:
            raise error_type("Filename must be entered.")

        if "/" in filename or "\\" in filename:
            raise error_type("Filename cannot contain a path.")

        if filename in (".", ".."):
            raise error_type("Invalid filename.")

        if not filename.lower().endswith(".json"):
            filename += ".json"

        return filename

    @staticmethod
    def _normalize_folder_name(folder_name: str | None, **kwargs) -> str:
        error_type = kwargs.get("error_type",DataManager.Exception.Folder.Create)

        if folder_name is None:
            folder_name = ''

        if not isinstance(folder_name, str):
            raise error_type("Folder name must be a string.")

        folder_name = folder_name.strip()

        if not folder_name:
            raise error_type("Folder name must be entered.")

        if not folder_name or folder_name in (".", ".."):
            raise error_type("Invalid folder name.")

        if "/" in folder_name or "\\" in folder_name:
            raise error_type("Folder name cannot contain a path.")

        return folder_name

    def _find_obj(self, path:str = '', split_obj:str="/", **kwargs) -> tuple[dict,list] | tuple[None,list]:
        key = kwargs.get("key",None)
        index = kwargs.get("index",None)
        if key is None and index is None:
            raise DataManager.Exception.Find("Key or index must be set.")
        if key is not None:
            index = None
        if index is not None and not isinstance(index, int):
            index = None
        value = kwargs.get("dt",self._data)
        completed_path = []
        splited_path = path.split(split_obj)
        for item in splited_path:
            item = item.strip()
            if item not in value.keys():
                printm(
                    self.name,
                    f"Directory with key '{item}' does not exist.",
                    "ERROR", "FIND", *completed_path,
                    col="red",
                    col1="red",
                    col2="red",
                    )
                return None, completed_path
            value = value[item]
            printm(
                self.name,f"Directory '{item}' found successfully.",
                "FIND", *completed_path,
                col="purple",
                col1="blue",
                col2="green"
            )
            completed_path.append(item)
        if key is not None:
            if key not in value.keys():
                printm(
                    self.name,f"Item with key '{key}' does not exist.",
                    "ERROR", "FIND", *completed_path,
                    col="red",
                    col1="red",
                    col2="red"
                )
                return None,completed_path
        elif index is not None:
            if len(value.keys()) >= index:
                printm(
                    self.name,f"Index {index} is unavailable({index} > {len(value.keys()) - 1}).",
                    "ERROR", "FIND", *completed_path,
                    col="red",
                    col1="red",
                    col2="red"
                )
                return None,completed_path
        else:
            raise DataManager.Exception.Find("Key or index must be set.")
        printm(
            self.name,f"Item with key '{key}' found successfully.",
            "FIND", *completed_path,
            col="purple",
            col1="blue",
            col2="green"
        )
        return value,completed_path

    def _refill_folders(self, path):
        if not isinstance(path, str) and not isinstance(path, Path):
            raise DataManager.Exception.Folder.Create("Unavailable path type.")
        path = Path(path).resolve()
        if self._workspace in path.parents:
            path = path.relative_to(self._workspace)
        if path.is_file():
            _path = path.__repr__().split("/")
            del _path[-1]
            path = ''
            for item in _path:
                path += item + '/'
            path = path.strip()
            path = Path(path).resolve()
        folder_path = Path()
        for item in path.__repr__().split("/"):
            self.create_folder(path=folder_path, folder_name=item)
            folder_path = folder_path / item
    
    @staticmethod
    def _unbox_dict(dct:dict) -> list[str]:
        if not isinstance(dct, dict):
            raise DataManager.Exception("Unavailable dict type.")
        if not dct:
            return []
        paths = []
        for key, value in dct.items():
            if isinstance(value, dict):
                if not value:
                    paths.append(f"{key}/")
                    continue
                gpaths = DataManager._unbox_dict(value) #gpaths = GotPaths
                for gpath in gpaths:
                    paths.append(f"{key}/{gpath}")

            else:
                paths.append(f"{key}")
        return paths
    
    # ---------------
    # Public funcs
    # ---------------

    # ------------------
    # Fast memory funcs
    # ------------------

    def save(self, key, value, *more_data,**kwargs) -> None:
        exists_ok = kwargs.get("exists_ok", False)
        path = kwargs.get("path","")
        if not isinstance(path, str):
            raise TypeError("path must be a str.")
        path = path.strip()
        _value = kwargs.get("dt",self._data)
        completed_path = []
        vt = "DATA"
        if _value != self._data:
            vt = "DT"
        completed_path.append(vt)
        if path:
            splited_path = path.split("/")
            for item in splited_path:
                item = item.strip()
                if item not in _value.keys():
                    _value[item] = {}
                    printm(self.name,f"Directory '{item}' created.", *completed_path, col="purple", col1="blue", col2=(0,25,255))
                _value = _value[item]
                completed_path.append(item)
        if not exists_ok and key in _value.keys():
            raise DataManager.Exception.Save(f"Data with key '{key}' already exists.")
        _value[key] = value
        printm(self.name, f"Data under key '{key}' saved successfully.", *completed_path,col="purple", col1="blue", col2="green")
        for _item in more_data:
            if not isinstance(_item, dict):
                printm(
                    self.name,f"Item can not be not a dict.({_item}).",
                    *completed_path
                )
                continue
            for _key, __value in _item.items():
                if _key not in _value.keys():
                    _value[_key] = __value
                    printm(self.name, f"Data under key '{_key}' saved successfully.", *completed_path,col="purple", col1="blue", col2="green")
                else:
                    printm(
                        self.name,
                        f"Item with key '{_key}' already exists.",
                        *completed_path
                    )
                    continue

    def set(self, value, **kwargs) -> bool:
        key = kwargs.get("key",None)
        index = kwargs.get("index",None)
        path = kwargs.get("path",None)
        if path is None:
            path = ''
        if not isinstance(path, str):
            raise TypeError("path must be a string.")
        path = path.strip()
        
        _value = kwargs.get("dt",self._data)
        if not isinstance(_value, dict):
            raise DataManager.Exception.Set("_value must be a dict.")
        completed_path = []
        vt = "DATA"
        if _value != self._data:
            vt = "DT"
        completed_path.append(vt)
        if path:
            _value,completed_path = self._find_obj(
                     key= key,
                     index= index,
                     path= path,
                     dt= _value
            )

            if not isinstance(completed_path, list):
                raise DataManager.Exception.Set("[System.Error] completed_path must be a list.")
        if _value is None or not isinstance(_value, dict):
            return False
        if key is not None:
            if key not in _value.keys():
                printm(
                    self.name,
                    f"Item with key '{key}' does not exist.",
                    "ERROR",*completed_path,
                    col="red",
                    col1="red",
                    col2="red"
                )
                return False
            _value[key] = value
            printm(
                self.name,
                f"Item with key '{key}' found and changed successfully.",
                *completed_path,
                col="purple",
                col1= "blue",
                col2= "green"
            )
        elif index is not None:
            i = 0
            for key in _value.keys():
                if i == index:
                    _value[key] = value
                    printm(
                        self.name,
                        f"Item with key '{key}'(index = {index}) found and changed successfully.",
                        *completed_path,
                        col="purple",
                        col1= "blue",
                        col2= "green"
                    )
                    break
                i += 1
        else:
            raise DataManager.Exception.Set("key or index must be set.")
        return True

    def get(self, **kwargs) -> list | Any:
        key = kwargs.get("key",None)
        index = kwargs.get("index",None)
        path = kwargs.get("path","")

        value = kwargs.get("dt",self._data)
        if not isinstance(value, dict):
            raise DataManager.Exception.Get("dt must be a dict.")

        completed_path = []
        vt = "DATA"
        if value != self._data:
            vt = "DT"
        completed_path.append(vt)

        if path:
            value,completed_path = self._find_obj(
                key= key,
                index = index,
                path= path,
                dt= value
            )

            if not isinstance(completed_path, list):
                raise DataManager.Exception.Get("[System.Error] completed_path must be a list.")
        if index is not None:
            i = 0
            for _key in value.keys():
                if i == index:
                    printm(
                        self.name,
                        f"Item with index '{index}' found successfully.",
                        *completed_path,
                        col="purple",
                        col1="blue",
                        col2="green"
                    )
                    key = _key
                    break
                i += 1
        if key is None:
            printm(
                self.name,
                f"Item with key '{key}' does not exist.",
                "ERROR", *completed_path
            )
            return None
        if key not in value.keys():
            printm(
                self.name,
                f"Item with key '{key}' does not exist.",
                "ERROR", *completed_path
            )
        printm(
             self.name,
             f"Item with key '{key}' found successfully.",
             *completed_path,
             col="purple",
             col1="blue",
             col2="green",
        )
        return value[key]

    def get_all_data(self) -> dict[str,Any] | None:
        if not self._data:
            return None
        return_dt = {}
        for path in self._unbox_dict(self._data):
            _path = path.rsplit('/',1)
            if len(_path) < 2:
                return_dt[path] = self.get(key=_path[0])
                continue
            key = _path[1]
            __path = _path[0]
            if not key:
                __path = _path[0].rsplit('/', 1)
                if len(__path) < 2:
                    return_dt[path] = self.get(key=__path[0])
                    continue
                key = __path[1]
                __path = __path[0]
            return_dt[path] = self.get(
                key=key,
                path=__path
            )

        return return_dt

    def delete(self, **kwargs) -> bool:
        key = kwargs.get("key",None)
        index = kwargs.get("index",None)
        path = kwargs.get("path",None)
        if path is None:
            path = ''
        if not isinstance(path, str):
            raise DataManager.Exception.Delete("path must be a string.")
        if not isinstance(index, int):
            index = None
        path = path.strip()
        completed_path = []
        
        value = kwargs.get("dt",self._data)
        if not isinstance(value, dict):
            raise DataManager.Exception.Delete("dt must be a dict.")
        if not value:
            raise DataManager.Exception.Delete("dt must not be empty.")
        if path:
            value,completed_path = self._find_obj(
                key= key,
                index= index,
                path= path,
                dt= value
            )

            if not isinstance(completed_path, list):
                raise DataManager.Exception.Delete("[System.Error] completed_path must be a list.")
        if index is not None:
            if index >= len(value):
                printm(
                    self.name,
                    "Unavailable index.",
                    "ERROR", *completed_path
                )
                return False
            i = 0
            for _key in value.keys():
                if i == index:
                    key = _key
                    break
                i += 1
        if key not in value.keys():
            printm(
                self.name,
                f"Item with key '{key}' does not exist.",
                "ERROR", *completed_path
            )
            return False
        del value[key]
        printm(
            self.name,
            f"Item with key '{key}' deleted successfully.",
            *completed_path,{"item":"DELETE", "color":"red"},
            col="purple",
            col1="blue",
            col2="green"
        )
        return True
    
    def clear(self):
        if not self._data:
            printm(
                self.name,
                "Data is empty.",
                "CLEAR"
            )
            return
        printm(
            self.name,
            "Starting clear....",
            "CLEAR",
            col="purple",
            col1="blue",
            col2="blue"
        )
        for dt in DataManager._unbox_dict(self._data):
            dtpath = dt.rsplit("/",1)
            if len(dtpath) < 2:
                dtkey = dtpath[0]
                dtpath = None
            else:
                dtkey = dtpath[1]
                dtpath = dtpath[0]
            self.delete(key=dtkey, path=dtpath)
        printm(
            self.name,
            "Data cleared successfully.",
            "CLEAR",
            col="purple",
            col1="blue",
            col2="green"
        )

    # ------------------------------
    # Permanent memory funcs
    # ------------------------------

    # ---------------
    # File funcs
    # ---------------

    def dump(self, data: dict, **kwargs):

        filename = kwargs.get("filename", None)

        filename = self._normalize_json_filename(
            filename=filename,
            error_type=DataManager.Exception.File.Dump
        )

        path = self._resolve_workspace_path(
            kwargs.get("path", ""),
            error_type=DataManager.Exception.File.Dump
        )

        if path.exists() and not path.is_dir():
            raise DataManager.Exception.File.Dump(
                "Target path must be a directory."
            )

        path.mkdir(parents=True, exist_ok=True)

        filepath = (path / filename).resolve()

        if not filepath.is_relative_to(self._workspace):
            raise DataManager.Exception.File.Dump(
                "File cannot be outside the workspace."
            )

        if filepath.exists():
            raise DataManager.Exception.File.Dump(
                f"File already exists: {filepath}. Use 'add_to_file()' instead."
            )

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        printm(
            self.name,
            "File dumped successfully.",
            "FILE", "DUMP", path/filename,
            col="purple",
            col1="blue",
            col2="green"
        )

    def add_to_file(self, *more_data, **kwargs):
        filename = self._normalize_json_filename(
            kwargs.pop("filename", None),
            error_type=DataManager.Exception.File.Add
        )
        filepath = self._resolve_workspace_path(
            kwargs.pop("filepath", None),
            error_type=DataManager.Exception.File.Add
        )
        file = self.get_file(filename=filename,path=filepath)
        kwargs.pop("dt", None)
        key = kwargs.get("key", None)
        value = kwargs.get("value", None)
        self.save(key, value, *more_data, dt=file, **kwargs)
        self.set_file(
            value=file,
            filepath=filepath,
            filename=filename
        )

    def get_file(self, **kwargs) -> dict | None:

        filename = self._normalize_json_filename(
            kwargs.get("filename", None),
            error_type=DataManager.Exception.File.Get
        )

        path = self._resolve_workspace_path(
            kwargs.get("path", kwargs.get("filepath", None)),
            error_type=DataManager.Exception.File.Get
        )

        filepath = (path / filename).resolve()

        if not filepath.is_relative_to(self._workspace):
            raise DataManager.Exception.File.Get(
                "File cannot be outside the workspace."
            )

        if not filepath.exists():
            raise DataManager.Exception.File.Get(
                "File does not exist."
            )

        if not filepath.is_file():
            raise DataManager.Exception.File.Get(
                "Path does not point to a file."
            )

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        printm(
            self.name,
            "File got successfully.",
            "FILE", filepath, "GET",
            col="purple",
            col1="blue",
            col2="green"
        )

        return data

    def get_from_file(self, **kwargs) -> list | Any | None:
        if self.workspace is None or not isinstance(self._workspace, Path) or is_folder_empty(self._workspace):
            return None
        path = kwargs.get("path",None)
        key = kwargs.get("key",None)
        index = kwargs.get("index",None)

        filename = kwargs.get("filename",None)
        filepath = kwargs.get("filepath",None)

        file = self.get_file(path=filepath, filename=filename)
        if file is None or not isinstance(file, dict):
            return None

        return self.get(key= key, index=index, path=path, dt=file)

    def set_file(self, **kwargs) -> bool:

        filename = self._normalize_json_filename(
            kwargs.get("filename", None),
            error_type=DataManager.Exception.File.Edit
        )

        path = self._resolve_workspace_path(
            kwargs.get("path", kwargs.get("filepath", None)),
            error_type=DataManager.Exception.File.Edit
        )

        new_file_equal = kwargs.get("value", {})

        if not isinstance(new_file_equal, dict):
            return False

        filepath = (path / filename).resolve()

        if not filepath.is_relative_to(self._workspace):
            raise DataManager.Exception.File.Edit(
                "File cannot be outside the workspace."
            )

        if not filepath.is_file():
            return False

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(new_file_equal, f, indent=4, ensure_ascii=False)

        printm(
            self.name,
            "File set successfully.",
            "FILE", filepath, "SET",
            col="purple",
            col1="blue",
            col2="green"
        )

        return True

    def set_in_file(self, **kwargs) -> bool:
        if self.workspace is None or not isinstance(self._workspace, Path) or is_folder_empty(self._workspace):
            return False
        path = kwargs.get("path",None)
        key = kwargs.get("key",None)
        value = kwargs.get("value",None)

        filename = kwargs.get("filename",None)
        filepath = kwargs.get("filepath",None)

        file = self.get_file(path=filepath, filename=filename)
        if file is None or not isinstance(file, dict):
            return False
        set_in_file = self.set(key=key, value=value, path=path, dt=file)
        if not set_in_file:
            return False

        return self.set_file(path=filepath, filename=filename, new_equal=file)

    def delete_file(self, filename: str, path: str | Path = "") -> bool:

        filename = self._normalize_json_filename(
            filename,
            error_type=DataManager.Exception.File.Delete
        )

        path = self._resolve_workspace_path(
            path,
            error_type=DataManager.Exception.File.Delete
        )

        filepath = (path / filename).resolve()

        if not filepath.is_relative_to(self._workspace):
            raise DataManager.Exception.File.Delete(
                "File cannot be outside the workspace."
            )
        if not filepath.exists():
            raise DataManager.Exception.File.Delete(
                "File does not exist."
            )

        if not filepath.is_file():
            raise DataManager.Exception.File.Delete(
                "Path does not point to a file."
            )

        filepath.unlink()

        printm(
            self.name,
            "File deleted successfully.",
            "FILE", filepath, {"item": "DELETE", "color": "red"},
            col="purple",
            col1="blue",
            col2="green"
        )

        return True

    def delete_in_file(self, **kwargs) -> bool:
        if self.workspace is None or not isinstance(self._workspace, Path) or is_folder_empty(self._workspace):
            return False
        key = kwargs.get("key",None)
        path = kwargs.get("path",None)

        filename = kwargs.get("filename",None)
        filepath = kwargs.get("filepath",None)

        file = self.get_file(path=filepath, filename=filename)
        if file is None:
            return False

        if not self.delete(key=key, path=path, dt=file):
            return False

        _ = self.set_file(path=filepath, filename=filename, new_equal=file)
        if _:
            printm(
                self.name,
                f"Item with key '{key}' was deleted successfully.",
                "FILE", path, {"item": "DELETE", "color":"red"},
                col="purple",
                col1="blue",
                col2="green"
            )
        else:
            printm(
                self.name,
                f"Couldn`t load back the file.",
                "FILE", path, {"item": "DELETE", "color": "red"},
                col="purple",
                col1="yellow",
                col2="red"
            )
        return _

    def move_file(self, **kwargs) -> bool:

        filename = self._normalize_json_filename(
            kwargs.get("filename", None),
            error_type=DataManager.Exception.File.Move
        )

        source = self._resolve_workspace_path(
            kwargs.get("path", ""),
            error_type=DataManager.Exception.File.Move
        )

        target = self._resolve_workspace_path(
            kwargs.get("target", None),
            error_type= DataManager.Exception.File.Move
        )

        source_file = (source / filename).resolve()
        target_file = (target / filename).resolve()

        if not source_file.is_relative_to(self._workspace):
            raise DataManager.Exception.File.Move("Invalid source path.")

        if not target_file.is_relative_to(self._workspace):
            raise DataManager.Exception.File.Move("Invalid target path.")

        if not source_file.is_file():
            raise DataManager.Exception.File.Move("Source file does not exist.")

        if target_file.exists():
            raise DataManager.Exception.File.Move("Target file already exists.")

        target.mkdir(parents=True, exist_ok=True)

        source_file.replace(target_file)

        printm(
            self.name,
            f"File moved successfully. New path: '{target_file}'.",
            "FILE", "MOVE",
            col="purple",
            col1="blue",
            col2="green"
        )

        return True

    # ---------------
    # Directory funcs
    # ---------------

    def create_folder(self, **kwargs) -> bool:

        folder_name = self._normalize_folder_name(
            kwargs.get("folder_name", None),
            error_type=DataManager.Exception.Folder.Create
        )

        path = self._resolve_workspace_path(
            kwargs.get("path", ""),
            error_type=DataManager.Exception.Folder.Create
        )

        if path.exists() and not path.is_dir():
            raise DataManager.Exception.Folder.Create(
                "Parent path must be a directory."
            )

        folder_path = (path / folder_name).resolve()

        if not folder_path.is_relative_to(self._workspace):
            raise DataManager.Exception.Folder.Create(
                "Folder cannot be outside the workspace."
            )

        folder_path.mkdir(parents=True, exist_ok=True)
        printm(
            self.name,
        "Folder created successfully.",
            "FOLDER", folder_path, "CREATE",
            col="purple",
            col1="blue",
            col2="green"
        )

        return True

    def get_folder(self, **kwargs) -> dict[str, dict|str] | None:

        folder_name = self._normalize_folder_name(
            kwargs.get("folder_name", None),
            error_type=DataManager.Exception.Folder.GetFiles
        )

        path = self._resolve_workspace_path(
            kwargs.get("path", None),
            error_type=DataManager.Exception.Folder.GetFiles
        )

        folder_path = (path / folder_name).resolve()

        if not folder_path.is_relative_to(self._workspace):
            raise DataManager.Exception.Folder.GetFiles(
                "Folder cannot be outside the workspace."
            )

        if not folder_path.exists():
            raise DataManager.Exception.Folder.GetFiles(
                "Folder does not exist."
            )

        if not folder_path.is_dir():
            raise DataManager.Exception.Folder.GetFiles(
                "Path must be a directory."
            )

        as_paths = kwargs.get("as_paths", False)

        if not isinstance(as_paths, bool):
            as_paths = False

        files = get_json_files(folder_path)

        return_data = {}

        if as_paths:
            for file in files:
                return_data[file.stem] = file.as_posix()
        else:
            for filepath in files:
                with open(filepath, "r", encoding="utf-8") as f:
                    return_data[filepath.stem] = json.load(f)
        get__ = ["GET"]
        if as_paths:
            get__.append("AS PATHS")
        printm(
            self.name,
            "Folder got successfully.",
            "FOLDER", *get__, self._resolve_workspace_path(folder_path).as_posix(),
            col="purple",
            col1="blue",
            col2="green"
        )

        return return_data

    def delete_folder(self, **kwargs) -> bool:

        folder_name = self._normalize_folder_name(
            kwargs.get("folder_name", None),
            error_type=DataManager.Exception.Folder.Delete
        )

        path = self._resolve_workspace_path(
            kwargs.get("path", None),
            error_type=DataManager.Exception.Folder.Delete
        )

        folder_path = (path / folder_name).resolve()

        if not folder_path.is_relative_to(self._workspace):
            raise DataManager.Exception.Folder.Delete(
                "Folder cannot be outside the workspace."
            )

        if folder_path == self._workspace:
            raise DataManager.Exception.Folder.Delete(
                "Cannot delete the workspace itself."
            )

        if not folder_path.exists():
            raise DataManager.Exception.Folder.Delete(
                "Folder does not exist."
            )

        if not folder_path.is_dir():
            raise DataManager.Exception.Folder.Delete(
                "Path must be a directory."
            )

        self.clear_folder(path=folder_path.as_posix().rsplit("/", 1)[0], folder_name=folder_name)
        folder_path.rmdir()

        printm(
            self.name,
            "Folder deleted successfully.",
            "FOLDER", "DELETE", folder_path,
            col="purple",
            col1="blue",
            col2="green"
        )

        return True

    def get_all_files(self) -> dict[str,dict] | None:
        if self._workspace is None:
            return None
        return_dt = {}
        for path in self._workspace.rglob("*"):
            path:Path
            if path.is_file():
                if path.suffix.lower == ".json":
                    with open(path, "r", encoding="utf-8") as f:
                        return_dt[path.relative_to(self._workspace).as_posix()] = json.load(f)
        return return_dt

    def move_folder(self, **kwargs) -> bool:
        folder_name = self._normalize_folder_name(
            kwargs.get("folder_name", None),
            error_type=DataManager.Exception.Folder.Move
        )
        path = self._resolve_workspace_path(
            kwargs.get("path", None),
            error_type=DataManager.Exception.Folder.Move
        )
        target = self._resolve_workspace_path(
            kwargs.get("target", None),
            error_type=DataManager.Exception.Folder.Move
        )

        folder_paths = self.get_folder(path=path, folder_name=folder_name, as_paths=True)
        folder_files_datas = self.get_folder(path=path, folder_name=folder_name, as_paths=False)

        if not isinstance(folder_files_datas, dict) or not isinstance(folder_paths, dict):
            return False

        folder_paths: dict[str, str]
        folder_files_datas: dict[str, dict]

        for pk, pv in dict(folder_paths).items():
            pv = Path(pv).expanduser().resolve().as_posix()
            folder_paths[pk] = pv

        folder:dict[str, dict[str,dict|str]] = {}

        for k, v in folder_paths.items():
            k:str
            v:str
            folder_files_datas[k]:dict
            folder[k] = {"path":v, "dt":folder_files_datas[k]}

        self.create_folder(path=target.parent, folder_name=target.name)

        _path_ = path
        del path
        splited_target = target.as_posix().split("/")

        for K, V in folder.items():
            K:str
            V:dict[str,dict|str]
            _K = V["path"]
            if not isinstance(_K, str):
                continue
            _k = self._resolve_workspace_path(_K)
            _k = _k.as_posix().split("/")[:-1]
            _K = target.as_posix() + '/'
            for rn1 in splited_target:
                if rn1 == _k[0]:
                    del _k[0]
                else:
                    break
            for rn2 in _k:
                _K += rn2 + '/'
            _K = Path(_K) / K
            _K = _K.resolve().as_posix()
            V["path"] = _K

        for K, V in folder.items():
            K:str
            V:dict[str,dict|str]
            vpath = V["path"]
            vpath:str
            filepath = vpath.rsplit("/",1)[0]
            filedata = V["dt"]
            if not isinstance(filedata, dict):
                continue
            self.dump(filedata, path=filepath, filename=K)

        self.delete_folder(path=_path_, folder_name=folder_name)

        printm(
            self.name,
            "Folder moved successfully.",
            "FOLDER", _path_/folder_name, "MOVED TO", target.resolve().as_posix(),
            col="purple",
            col1="blue",
            col2="green"
        )

        return True

    def clear_folder(self, **kwargs):
        folder_name = self._normalize_folder_name(
            kwargs.get("folder_name", kwargs.get("foldername",None)),
            error_type=DataManager.Exception.Folder.Clear
        )
        path = self._resolve_workspace_path(
            kwargs.get("path", kwargs.get("folder_path", kwargs.get("folderpath",None)),),
            error_type=DataManager.Exception.Folder.Clear
        )
        fullpath= path / folder_name
        for _path in fullpath.rglob("*"):
            if _path.is_dir():
                _folder_name = _path.name
                _folder_path = _path.parent
                self.clear_folder(path=_folder_path, folder_name=_folder_name)
                self.delete_folder(path=_folder_path, folder_name=_folder_name)
                continue
            filename = _path.name
            filepath = _path.parent
            self.delete_file(path=filepath, filename=filename)

    def get_all(self) -> dict[str, dict[str,Any] | None]:
        return {
            "files": self.get_all_files(),
            "data" : self.get_all_data()
        }

    def __repr__(self) -> str:
        return f"DataManager(name='{self.name}', data= {self.get_all()})"