"""Mantiene el orden de la salida en Windows sin ocultar la barra del sistema."""
import sys
from functools import lru_cache
import ctypes as ct
from ctypes import wintypes as wt
from PySide6.QtCore import QTimer


@lru_cache(maxsize=1)
def _api():
    user = ct.WinDLL('user32')
    user.GetWindow.restype = wt.HWND
    user.GetWindow.argtypes = (wt.HWND, wt.UINT)
    user.GetClassNameW.argtypes = (wt.HWND, wt.LPWSTR, ct.c_int)
    user.GetWindowRect.argtypes = (wt.HWND, ct.POINTER(wt.RECT))
    user.IsWindowVisible.argtypes = (wt.HWND,)
    user.SetWindowPos.argtypes = (wt.HWND, wt.HWND, ct.c_int, ct.c_int, ct.c_int, ct.c_int, wt.UINT)
    return user


def cubrir_barra(hwnd):
    user = _api()
    nombre = ct.create_unicode_buffer(128)
    pantalla, barra, zona = wt.RECT(), wt.RECT(), wt.RECT()
    if not user.GetWindowRect(hwnd, ct.byref(pantalla)):
        return
    otro = hwnd
    for _ in range(128):
        otro = user.GetWindow(otro, 3)  # GW_HWNDPREV
        if not otro:
            return
        if not user.IsWindowVisible(otro):
            continue
        if not user.GetClassNameW(otro, nombre, len(nombre)):
            continue
        if nombre.value not in ("Shell_TrayWnd", "Shell_SecondaryTrayWnd"):
            continue
        if (user.GetWindowRect(otro, ct.byref(barra))
                and user.IntersectRect(ct.byref(zona), ct.byref(pantalla), ct.byref(barra))):
            # HWND_TOPMOST, sin activar, cambiar tamaÃ±o ni mover el destino.
            user.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0013)
            return


class GuardiaSalida(QTimer):
    def __init__(self, salida):
        super().__init__(salida)
        self.salida = salida
        self.setInterval(60)
        self.timeout.connect(self.comprobar)

    def iniciar(self):
        if sys.platform == "win32" and self.salida.screen() and self.salida.isFullScreen():
            self.start()
            self.comprobar()

    def comprobar(self):
        if not self.salida.isVisible() or not self.salida.isFullScreen():
            self.stop()
        else:
            cubrir_barra(int(self.salida.winId()))
