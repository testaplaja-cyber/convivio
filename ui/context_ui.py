import sys
from typing import Any

import pygame


def process_input(game: Any) -> None:
    """Process pygame events and map them to game actions.

    This extracts the large input handling block from `main.py` to keep UI logic
    separated from game logic. It mirrors behavior of the original code.
    """
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            game._save_persistent()
            pygame.quit()
            sys.exit()

        if e.type == pygame.KEYDOWN:
            if game.lottery_input_mode and game.dialogue.open and e.key == pygame.K_ESCAPE:
                game.lottery_input_mode = False
                game.lottery.numbers = []
                game.lottery_current_selection = 0
                game.lottery_input_buffer = ""
                game.lottery_handler.lottery_menu()
                continue

            if game.dieci_input_mode and game.dialogue.open and e.key == pygame.K_ESCAPE:
                game.dieci_input_mode = False
                game.dieci_numbers = []
                game.dieci_current_selection = 0
                game.dieci_input_buffer = ""
                game.lottery_handler.dieci_menu()
                continue

            if e.key == pygame.K_ESCAPE:
                if game.dialogue.open:
                    game.dialogue.close()
                    game.lottery_input_mode = False
                    game.lottery_input_buffer = ""
                else:
                    game.paused = not game.paused

            # Lottery input handling
            if game.lottery_input_mode and game.dialogue.open:
                if e.key >= pygame.K_0 and e.key <= pygame.K_9:
                    digit = chr(e.key)
                    new_number = game.lottery_input_buffer + digit
                    if len(new_number) > 2:
                        continue
                    num_val = int(new_number)
                    if num_val >= 1 and num_val <= 90:
                        game.lottery_input_buffer = new_number
                        game.lottery_handler.lottery_select_next_number()
                elif e.key == pygame.K_BACKSPACE:
                    if game.lottery_input_buffer:
                        game.lottery_input_buffer = game.lottery_input_buffer[:-1]
                        game.lottery_handler.lottery_select_next_number()
                elif e.key == pygame.K_RETURN:
                    if game.lottery_input_buffer:
                        num_val = int(game.lottery_input_buffer)
                        if num_val >= 1 and num_val <= 90:
                            if num_val not in game.lottery.numbers:
                                game.lottery.numbers.append(num_val)
                                game.lottery_input_buffer = ""
                                game.lottery_current_selection += 1
                                game.lottery_handler.lottery_select_next_number()
                            else:
                                msg = f"Il {num_val} l'hai già messo."
                                game.queue_popup("Lotteria", [game.fede.voice(msg)])
                                game.lottery_input_buffer = ""
                                game.lottery_handler.lottery_select_next_number()
                        else:
                            msg = "Da 1 a 90. Non è complicato."
                            game.queue_popup("Lotteria", [game.fede.voice(msg)])
                            game.lottery_input_buffer = ""
                            game.lottery_handler.lottery_select_next_number()
                continue

            # Dieci input handling
            if game.dieci_input_mode and game.dialogue.open:
                if e.key >= pygame.K_0 and e.key <= pygame.K_9:
                    digit = chr(e.key)
                    new_number = game.dieci_input_buffer + digit
                    if len(new_number) > 2:
                        continue
                    num_val = int(new_number)
                    if 1 <= num_val <= 90:
                        game.dieci_input_buffer = new_number
                        game.lottery_handler.dieci_select_next_number()
                elif e.key == pygame.K_BACKSPACE:
                    if game.dieci_input_buffer:
                        game.dieci_input_buffer = game.dieci_input_buffer[:-1]
                        game.lottery_handler.dieci_select_next_number()
                elif e.key == pygame.K_RETURN:
                    if game.dieci_input_buffer:
                        num_val = int(game.dieci_input_buffer)
                        if 1 <= num_val <= 90:
                            if num_val not in game.dieci_numbers:
                                game.dieci_numbers.append(num_val)
                                game.dieci_input_buffer = ""
                                game.dieci_current_selection += 1
                                game.lottery_handler.dieci_select_next_number()
                            else:
                                msg = f"Il {num_val} l'hai già messo."
                                game.queue_popup("Dieci e Lotto", [game.fede.voice(msg)])
                                game.dieci_input_buffer = ""
                                game.lottery_handler.dieci_select_next_number()
                        else:
                            msg = "Da 1 a 90. Non è complicato."
                            game.queue_popup("Dieci e Lotto", [game.fede.voice(msg)])
                            game.dieci_input_buffer = ""
                            game.lottery_handler.dieci_select_next_number()
                continue

            if game.dialogue.open:
                if game.dialogue.choices:
                    if e.key == pygame.K_UP:
                        game.dialogue.sel = (game.dialogue.sel - 1) % len(game.dialogue.choices)
                    elif e.key == pygame.K_DOWN:
                        game.dialogue.sel = (game.dialogue.sel + 1) % len(game.dialogue.choices)
                    elif e.key in (pygame.K_RETURN, pygame.K_e):
                        ch = game.dialogue.choices[game.dialogue.sel]
                        if ch.disabled:
                            game.queue_popup(
                                "Federica", [game.fede.voice(ch.reason or "Non posso.")]
                            )
                        else:
                            game._resolve_action(ch.action, ch.data)
                continue

            # Phone (TAB / P)
            if e.key in (pygame.K_TAB, pygame.K_p):
                game.audio_manager.play("menu_open")
                game.open_phone()

            # Inventory (I)
            if e.key == pygame.K_i:
                game.open_inventory()

            # Stats (S)
            if e.key == pygame.K_s:
                game.show_stats_popup()

            # Quick save (1-3)
            if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                slot = e.key - pygame.K_1
                game._save_game(slot)
                game.audio_manager.play("save_game")
                game.queue_popup(
                    "Salvataggio",
                    [game.fede.voice(f"Salvato nello slot {slot + 1}. Ora posso respirare.")],
                )

            # Interact
            if e.key == pygame.K_e:
                candidates = game._nearby_candidates(max_dist=200)
                if not candidates:
                    continue
                if len(candidates) == 1:
                    c = candidates[0]
                    if c["type"] == "item":
                        game._take_item(c["item"])
                    else:
                        game.interact(c["id"])
                else:
                    game.open_context_menu(candidates)
