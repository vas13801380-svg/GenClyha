                    ft.Container(height=10),
                    ft.ElevatedButton(
                        "ЗАПУСТИТЬ РАБОЧИЙ ПРОЦЕСС",
                        on_click=demo_action,
                        bgcolor=ACCENT_BLUE,
                        color="#ffffff",
                        height=48,
                        width=float("inf"),
                    ),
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
        page.add(
            ft.Text(
                f"Ошибка запуска:\n{traceback.format_exc()}",
                color="#ef4444",
                size=12,
                selectable=True,
            )
        )
        page.update()


ft.run(main)
