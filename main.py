import os
import uuid
import time
import hmac
import hashlib
import base64
import threading
import traceback
import flet as ft

SECRET_KEY = b"Moi_Sekretny_Parol_2026"
WHATSAPP_INFO = "+7 (707) 359-64-15"
DEVELOPER_NAME = "Искаков В Г"

BG_DEEP = "#0b132b"
GLASS_CARD = "#1c2541"
GLASS_BORDER = "#3a506b"
ACCENT_BLUE = "#2563eb"
ACCENT_GREEN = "#10b981"
TEXT_MAIN = "#f8fafc"
TEXT_MUTED = "#94a3b8"

def get_app_dir() -> str:
    base = os.getenv("FLET_APP_STORAGE_DATA") or os.path.expanduser("~")
    os.makedirs(base, exist_ok=True)
    return base

def get_device_id(device_id_file: str) -> str:
    if os.path.exists(device_id_file):
        try:
            with open(device_id_file, "r", encoding="utf-8") as f:
                saved_id = f.read().strip()
                if saved_id:
                    return saved_id
        except Exception:
            pass
    raw = f"{uuid.uuid4()}-{time.time()}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest().upper()
    new_id = f"{digest[:4]}-{digest[4:8]}-{digest[8:12]}"
    try:
        with open(device_id_file, "w", encoding="utf-8") as f:
            f.write(new_id)
    except Exception:
        pass
    return new_id

def verify_key(key: str, current_hwid: str) -> int:
    try:
        decoded = base64.urlsafe_b64decode(key.strip().encode("utf-8")).decode("utf-8")
        key_hwid, expire_str, signature = decoded.split("|")
        if key_hwid != current_hwid:
            return 0
        payload = f"{key_hwid}:{expire_str}".encode("utf-8")
        expected_sig = hmac.new(SECRET_KEY, payload, hashlib.sha256).hexdigest()[:14]
        if hmac.compare_digest(signature, expected_sig):
            expire_ts = int(expire_str)
            if expire_ts > time.time():
                return expire_ts
    except Exception:
        pass
    return 0

def get_saved_expiration(license_file: str, current_hwid: str) -> int:
    if os.path.exists(license_file):
        try:
            with open(license_file, "r", encoding="utf-8") as f:
                return verify_key(f.read(), current_hwid)
        except Exception:
            pass
    return 0

def main(page: ft.Page):
    try:
        page.title = f"Программа — {DEVELOPER_NAME}"
        page.bgcolor = BG_DEEP
        page.theme_mode = ft.ThemeMode.DARK
        page.padding = 20
        page.scroll = ft.ScrollMode.AUTO

        app_dir = get_app_dir()
        license_file = os.path.join(app_dir, "license.dat")
        device_id_file = os.path.join(app_dir, "device_id.dat")
        current_hwid = get_device_id(device_id_file)
        timer_running = False

        def show_snack(message: str, color: str = ACCENT_BLUE):
            snack = ft.SnackBar(
                content=ft.Text(message, color="#ffffff", weight=ft.FontWeight.BOLD),
                bgcolor=color,
            )
            page.overlay.append(snack)
            snack.open = True
            page.update()

        def build_glass_card(content_controls: list, border_color: str = GLASS_BORDER):
            return ft.Container(
                content=ft.Column(content_controls, spacing=10),
                bgcolor=GLASS_CARD,
                border=ft.Border.all(1, border_color),
                border_radius=12,
                padding=16,
            )

        def show_activation_screen():
            nonlocal timer_running
            timer_running = False
            page.controls.clear()

            key_input = ft.TextField(
                hint_text="Вставьте ключ активации...",
                bgcolor="#0f172a",
                border_color=GLASS_BORDER,
                color="#ffffff",
                text_style=ft.TextStyle(font_family="monospace"),
            )

            async def copy_id_click(e):
                await page.clipboard.set(current_hwid)
                show_snack(f"ID ({current_hwid}) скопирован!", ACCENT_BLUE)

            async def paste_key_click(e):
                clip = await page.clipboard.get()
                if clip:
                    key_input.value = clip
                    page.update()

            def activate_click(e):
                exp = verify_key(key_input.value or "", current_hwid)
                if exp > 0:
                    try:
                        with open(license_file, "w", encoding="utf-8") as f:
                            f.write(key_input.value.strip())
                    except Exception:
                        pass
                    show_main_screen(exp)
                else:
                    show_snack("Ошибка: ключ не подходит или истёк!", "#ef4444")

            header_card = build_glass_card(
                [ft.Text("АКТИВАЦИЯ ПРОГРАММЫ", size=18, weight=ft.FontWeight.BOLD, color=TEXT_MAIN)],
                border_color="#5bc0be",
            )
            dev_card = build_glass_card(
                [
                    ft.Text(f"Разработчик: {DEVELOPER_NAME}", size=14, weight=ft.FontWeight.BOLD, color="#ffd166"),
                    ft.Text(f"WhatsApp для получения кода:\n{WHATSAPP_INFO}", size=14, color="#6fffe9"),
                ],
                border_color="#6fffe9",
            )
            id_card = build_glass_card(
                [
                    ft.Text("Ваш ID устройства (отправьте разработчику):", size=13, color=TEXT_MUTED),
                    ft.Container(
                        content=ft.Text(
                            current_hwid,
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color="#ffd166",
                            font_family="monospace",
                            text_align=ft.TextAlign.CENTER,
                            selectable=True,
                        ),
                        bgcolor="#0f172a",
                        padding=12,
                        border_radius=8,
                        alignment=ft.Alignment.CENTER,
                    ),
                    ft.ElevatedButton(
                        "Копировать ID",
                        icon=ft.Icons.COPY,
                        on_click=copy_id_click,
                        bgcolor=ACCENT_BLUE,
                        color="#ffffff",
                        width=float("inf"),
                    ),
                ]
            )
            input_card = build_glass_card(
                [
                    ft.Text("Введите полученный ключ активации:", size=13, color=TEXT_MUTED),
                    key_input,
                    ft.Row(
                        [
                            ft.ElevatedButton("Вставить", icon=ft.Icons.PASTE, on_click=paste_key_click, bgcolor=ACCENT_BLUE, color="#ffffff", expand=True),
                            ft.ElevatedButton("АКТИВИРОВАТЬ", icon=ft.Icons.CHECK_CIRCLE, on_click=activate_click, bgcolor=ACCENT_GREEN, color="#ffffff", expand=True),
                        ],
                        spacing=10,
                    ),
                ]
            )
            page.add(ft.Column([header_card, dev_card, id_card, input_card], spacing=14))
            page.update()

        def show_main_screen(expire_ts: int):
            nonlocal timer_running
            page.controls.clear()
            timer_running = True

            timer_text = ft.Text("Осталось: --:--:--", size=15, weight=ft.FontWeight.BOLD, color="#ff8fa3", font_family="monospace")

            def demo_action(e):
                show_snack("Основная функция выполнена успешно!", ACCENT_GREEN)

            top_bar = build_glass_card(
                [
                    ft.Row(
                        [
                            ft.Text("Главное меню", size=16, weight=ft.FontWeight.BOLD, color=TEXT_MAIN),
                            timer_text,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Text(f"Разработчик: {DEVELOPER_NAME}", size=12, color="#ffd166"),
                ],
                border_color="#5bc0be",
            )
            workspace_card = build_glass_card(
                [
                    ft.Text("Добро пожаловать! Полный функционал разблокирован.", size=16, weight=ft.FontWeight.BOLD, color="#6fffe9"),
                    ft.Text("Здесь вы можете разместить кнопки, поля ввода и инструменты вашей мобильной программы.", size=14, color=TEXT_MUTED),
                    ft.Container(height=10),
                    ft.ElevatedButton("ЗАПУСТИТЬ РАБОЧИЙ ПРОЦЕСС", on_click=demo_action, bgcolor=ACCENT_BLUE, color="#ffffff", height=48, width=float("inf")),
                ]
            )
            page.add(ft.Column([top_bar, workspace_card], spacing=16))
            page.update()

            def timer_loop():
                while timer_running:
                    remaining = int(expire_ts - time.time())
                    if remaining <= 0:
                        show_snack("Срок действия ключа завершён!", "#ef4444")
                        show_activation_screen()
                        break
                    hours, rem = divmod(remaining, 3600)
                    minutes, seconds = divmod(rem, 60)
                    timer_text.value = f"Осталось: {hours:02d}:{minutes:02d}:{seconds:02d}"
                    try:
                        page.update()
                    except Exception:
                        break
                    time.sleep(1)

            threading.Thread(target=timer_loop, daemon=True).start()

        expiration = get_saved_expiration(license_file, current_hwid)
        if expiration > 0:
            show_main_screen(expiration)
        else:
            show_activation_screen()

    except Exception:
        page.controls.clear()
        page.add(ft.Text(f"Ошибка запуска:\n{traceback.format_exc()}", color="#ef4444", size=12, selectable=True))
        page.update()

ft.run(main)
