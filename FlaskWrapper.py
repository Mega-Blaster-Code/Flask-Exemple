import os
import re
from flask import *

FILES_TYPES = {
    "txt": "text/plain",
    "html": "text/html",
    "css": "text/css",
    "js": "application/javascript",
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "gif": "image/gif",
}

def _getFileContentType(path: str) -> str:
    _, extension = os.path.splitext(path)

    if not extension:
        return "application/octet-stream"

    extension = extension[1:].lower()

    return FILES_TYPES.get(extension, "application/octet-stream")

def _combineDisc(dic1: dict, dic2: dict) -> dict:
	result = {}
	for key in dic1.keys():
		result[key] = dic1[key]
	for key in dic2.keys():
		result[key] = dic2[key]
	return result

def _isFolder(path: str) -> bool:
	return os.path.isdir(path)

def _fileExist(path: str) -> bool:
	return os.path.exists(path)

def _openFile(path: str) -> str:
	with open(path, "rb") as arq:
		return arq.read()

def _cutPath(path: str, cut_start: int) -> str:
	_c = path[cut_start:]
	if _c.strip() == "":
		return "/"
	return _c

def _normalizePath(path: str) -> str:
	path = path.strip()
	path = "/" + path
	path = re.sub(r"[\\/]+", "/", path)
	return path

class FWS():
	def __init__(self):
		self.app = Flask(__name__)
		self._error_content = "..$.."
		pass
	
	def SetErrorPage(self, path: str):
		content = _openFile(path)
		self._error_content = content
	
	def GenerateErrorRunTime(self, error_code: int) -> str:
		return self._error_content.replace(b"..$..", str(error_code).encode())

	def LoadFiles(self, path: str, init_path: str | None = None) -> dict:
		files = {}
		def _new_file(path: str, new_path: str, init_path: str, files: dict, set_path: str | None = None) -> None:
			content = _openFile(new_path)
			
			if init_path:
				cuted_path = _cutPath(set_path or new_path, len(init_path))
			else:
				cuted_path = _cutPath(set_path or new_path, len(path))

			files[cuted_path] = [new_path, content]
		
		dir = os.listdir(path)

		index_path = f"{path}/index.html"
		if _fileExist(index_path):
			_new_file(path, index_path, init_path, files, set_path=path)
			_new_file(path, index_path, init_path, files, set_path=path+"/")

		for name in dir:
			new_path = f"{path}/{name}"
			if _isFolder(new_path):
				if init_path:
					files = _combineDisc(self.LoadFiles(new_path, init_path), files)
				else:
					files = _combineDisc(self.LoadFiles(new_path, path), files)
			else:
				_new_file(path, new_path, init_path, files)
		return files

	def GenerateFuncs(self, Files: dict) -> None:
		@self.app.route('/', defaults={'path': ''})
		@self.app.route('/<path:path>')
		def ANY(path):
			norm_path = _normalizePath(path)
			print(f"TRY {norm_path}")

			info = Files.get(norm_path)

			if info is None:
				return self.GenerateErrorRunTime(404), 404

			file_path = info[0]
			content = info[1]

			return Response(content, mimetype=_getFileContentType(file_path) or "text/plain")