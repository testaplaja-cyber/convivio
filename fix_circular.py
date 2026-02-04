#!/usr/bin/env python3
"""Fix circular imports by aliasing Game as GameType in TYPE_CHECKING blocks."""

files = [
    'systems/events_system_extended.py',
    'systems/delivery.py',
    'handlers/menu_handler.py',
    'handlers/news_handler.py',
    'handlers/lottery_handler.py'
]

for fname in files:
    try:
        with open(fname, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if 'if TYPE_CHECKING:' in content and 'from main import Game' in content:
            content = content.replace('from main import Game', 'from main import Game as GameType')
            content = content.replace('game: "Game"', 'game: "GameType"')
            
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f'Updated {fname}')
    except Exception as e:
        print(f'Error with {fname}: {e}')
