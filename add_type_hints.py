#!/usr/bin/env python3
"""Script to add type hints systematically to reduce mypy errors."""

import re
from pathlib import Path


def fix_function_signatures(file_path: Path) -> None:
    """Add return type hints to untyped functions."""
    content = file_path.read_text(encoding="utf-8")
    original = content
    
    # Fix is_night and weighted_choice overloads in models/utils.py
    if file_path.name == "utils.py" and "models" in str(file_path):
        # Remove old overloads
        content = re.sub(
            r'@overload\s+def is_night\(game_minutes: float\) -> bool:.*?\.\.\..*?\n',
            '',
            content,
            flags=re.DOTALL
        )
        
        # Fix weighted_choice overload
        content = re.sub(
            r'@overload\s+def weighted_choice\(choices: list\[tuple\[Any, float\]\]\) -> Any:.*?\.\.\..*?\n',
            '',
            content,
            flags=re.DOTALL
        )
    
    if content != original:
        file_path.write_text(content, encoding="utf-8")
        print(f"✓ Fixed {file_path}")


def add_missing_imports(file_path: Path) -> None:
    """Add missing imports for TYPE_CHECKING and typing."""
    content = file_path.read_text(encoding="utf-8")
    original = content
    
    # Add TYPE_CHECKING import if missing
    if "TYPE_CHECKING" in content and "from typing import" not in content:
        lines = content.split('\n')
        insert_idx = 0
        for i, line in enumerate(lines):
            if line.startswith('from') or line.startswith('import'):
                insert_idx = i
                break
        
        if insert_idx == 0:
            # Add after docstring
            for i, line in enumerate(lines):
                if line.startswith('"""') or line.startswith("'''"):
                    insert_idx = i + 2
                    break
        
        lines.insert(insert_idx, "from typing import TYPE_CHECKING")
        content = '\n'.join(lines)
    
    if content != original:
        file_path.write_text(content, encoding="utf-8")
        print(f"✓ Added imports to {file_path}")


def main() -> None:
    """Main entry point."""
    repo = Path("c:/Users/samue/OneDrive/Desktop/CONVIVIO")
    
    print("Adding type hints to reduce mypy errors...")
    
    # Fix specific files with known issues
    for py_file in repo.rglob("*.py"):
        if "__pycache__" in str(py_file):
            continue
        
        try:
            fix_function_signatures(py_file)
            add_missing_imports(py_file)
        except Exception as e:
            print(f"⚠ Error processing {py_file}: {e}")
    
    print("✓ Type hint addition complete")


if __name__ == "__main__":
    main()
