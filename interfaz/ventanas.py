"""Enumeración de ventanas del escritorio actual, incluidas las minimizadas."""
import ctypes
from ctypes import wintypes as wt
from dataclasses import dataclass
import os
from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication


def disponible():
    return sys.platform == "win32" and QApplication.platformName() == "windows"


@dataclass(frozen=True)
class Ventana:
    hwnd: int
    pid: int
    titulo: str
    minimizada: bool
    aplicacion: str = ""

    def vigente(self):
        return proceso(self.hwnd) == self.pid and bool(user.IsWindow(self.hwnd))

    def minimizada_ahora(self):
        return bool(user.IsIconic(self.hwnd))

    def restaurar(self):
        if self.vigente() and self.minimizada_ahora():
            user.ShowWindowAsync(self.hwnd, 4)  # SW_SHOWNOACTIVATE


if sys.platform == "win32":
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
    kernel.OpenProcess.restype = wt.HANDLE
    kernel.QueryFullProcessImageNameW.argtypes = [wt.HANDLE, wt.DWORD, wt.LPWSTR, ctypes.POINTER(wt.DWORD)]
    kernel.CloseHandle.argtypes = [wt.HANDLE]
    user = ctypes.WinDLL("user32", use_last_error=True)
    dwm = ctypes.WinDLL("dwmapi")
    callback = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    user.MonitorFromWindow.argtypes = [wt.HWND, wt.DWORD]
    user.MonitorFromWindow.restype = wt.HANDLE
    user.SetForegroundWindow.argtypes = [wt.HWND]
    user.EnumWindows.argtypes = [callback, wt.LPARAM]
    user.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
    user.GetWindowTextW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
    user.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
    user.GetWindowLongW.argtypes = [wt.HWND, ctypes.c_int]
    user.ShowWindowAsync.argtypes = [wt.HWND, ctypes.c_int]
    for funcion in (user.IsWindowVisible, user.IsWindow, user.IsIconic):
        funcion.argtypes = [wt.HWND]
    dwm.DwmGetWindowAttribute.argtypes = [wt.HWND, wt.DWORD, ctypes.c_void_p, wt.DWORD]


def proceso(hwnd):
    pid = wt.DWORD()
    user.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def aplicacion(pid):
    handle = kernel.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return ""
    try:
        nombre = ctypes.create_unicode_buffer(1024)
        largo = wt.DWORD(len(nombre))
        if kernel.QueryFullProcessImageNameW(handle, 0, nombre, ctypes.byref(largo)):
            return Path(nombre.value).stem
        return ""
    finally:
        kernel.CloseHandle(handle)


def listar():
    ventanas = []
    nombres = {}

    @callback
    def visitar(hwnd, _):
        if not user.IsWindowVisible(hwnd):
            return True
        pid = proceso(hwnd)
        if not pid or pid == os.getpid():
            return True
        oculta = wt.DWORD()
        dwm.DwmGetWindowAttribute(hwnd, 14, ctypes.byref(oculta), ctypes.sizeof(oculta))
        estilo = user.GetWindowLongW(hwnd, -20)
        if oculta.value or (estilo & 0x80 and not estilo & 0x40000):
            return True
        clase = ctypes.create_unicode_buffer(256)
        user.GetClassNameW(hwnd, clase, len(clase))
        if clase.value in {"Progman","WorkerW","Shell_TrayWnd","Shell_SecondaryTrayWnd"}:
            return True
        nombre = ctypes.create_unicode_buffer(1024)
        user.GetWindowTextW(hwnd,nombre,len(nombre))
        titulo = nombre.value.strip()
        if titulo and titulo != "Congregación" and not titulo.startswith("Proyector Adventista"):
            if pid not in nombres:
                nombres[pid] = aplicacion(pid)
            ventanas.append(Ventana(hwnd,pid,titulo,bool(user.IsIconic(hwnd)),nombres[pid]))
        return True

    if not user.EnumWindows(visitar,0):
        raise ctypes.WinError(ctypes.get_last_error())
    return ventanas

def activar_en_operador(ventana, operador):
    if not disponible() or not ventana.vigente():
        return False
    monitor = user.MonitorFromWindow(operador, 0)
    if not monitor or monitor != user.MonitorFromWindow(ventana.hwnd, 0):
        return False
    if ventana.minimizada_ahora():
        ventana.restaurar()
    return bool(user.SetForegroundWindow(ventana.hwnd))
