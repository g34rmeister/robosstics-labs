#!/usr/bin/env python3
"""Writes the programs of the lessons into the folders of the labs. With --check it only says whether they are still the same."""
import sys
from pathlib import Path

from lesson import block_with

ROOT = Path(__file__).resolve().parent.parent
FILES = {   # file: (lesson, a line that only this program has)
    '4-4-turtlesim/code/callback_demo.py': ('4-4', 'def run_timer(callback, times):'),
    '4-4-turtlesim/code/draw_circle.py': ('4-4', 'class DrawCircleNode(Node):'),
    '4-4-turtlesim/code/pose_subscriber.py': ('4-4', 'class PoseSubscriberNode(Node):'),
}

different = []
for name, (lesson, line) in FILES.items():
    path, code = ROOT / name, block_with(lesson, line)
    if '--check' in sys.argv:
        if not path.is_file() or path.read_text(encoding='utf-8') != code:
            different.append(name)
    else:
        path.write_text(code, encoding='utf-8')
        print('written', name)
if different:
    raise SystemExit('Not the same as in the lesson: ' + ', '.join(different) + '\nRun python3 tools/code_from_lessons.py and look at the change.')
if '--check' in sys.argv:
    print(f'{len(FILES)} programs are the same as in the lessons.')
