#!/usr/bin/env python3
"""Does lab 4.4 the way the lesson says, with the lesson's own commands, and makes the usual mistakes on purpose on the way.
check.py has to name each mistake, and to pass at the end. Then it looks whether the turtle can be seen on the desktop.

Runs in the lab's container, where ~/ros2_ws is still empty (see .github/workflows/labs.yml).
"""
import base64
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from lesson import block_with, programs

ROOT = Path(__file__).resolve().parent.parent
LAB, SPACE = ROOT / '4-4-turtlesim', Path('~/ros2_ws').expanduser()
PACKAGE = SPACE / 'src/my_robot_controller'
PROGRAMS = PACKAGE / 'my_robot_controller'
wrong = []


def sh(commands):
    """Runs commands as a learner would, in a new terminal with ROS 2 loaded."""
    print('$ ' + commands.strip().replace('\n', '\n$ '), flush=True)
    r = subprocess.run(['bash', '-c', 'source /opt/ros/lyrical/setup.bash\nset -e\n' + commands], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode:
        sys.exit(f'{r.stdout}\nStopped with {r.returncode}: {commands}')
    return r.stdout


def expect(what, text, passes=False):
    """Runs the learner's check, and looks for this text in what it says."""
    t = time.monotonic()
    r = subprocess.run(['bash', '-c', 'source /opt/ros/lyrical/setup.bash && cd ~/ros2_ws && python3 check.py'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    good = text in r.stdout and (r.returncode == 0) == passes
    print(f'{"right" if good else "WRONG"}: {what} ({time.monotonic() - t:.0f} s)\n' + ''.join(f'    | {line}\n' for line in r.stdout.splitlines()), flush=True)
    if not good:
        wrong.append(what)


def with_mistake(program, old, new, text):
    path = PROGRAMS / program
    code = path.read_text(encoding='utf-8')
    if code.count(old) != 1:
        sys.exit(f'{program} no longer has "{old}" once. Look at the lesson and at tools/do_lab_4_4.py.')
    path.write_text(code.replace(old, new), encoding='utf-8')
    expect(f'{program} with {new}', text)
    path.write_text(code, encoding='utf-8')


# ---- the package, step by step --------------------------------------------------------------------------------------
if (SPACE / 'src').exists():
    sys.exit('~/ros2_ws has work in it. This script is for a new container.')
expect('nothing there yet', 'There is no package my_robot_controller')
sh(block_with('4-4', 'mkdir -p ~/ros2_ws/src') + block_with('4-4', 'ros2 pkg create'))
expect('made, but not built', 'The package is not built')
for name in ('draw_circle.py', 'pose_subscriber.py'):
    shutil.copy(LAB / 'code' / name, PROGRAMS / name)
build = block_with('4-4', 'colcon build --symlink-install')
sh(build)
expect('built, but the two commands are not in setup.py', 'does not know the commands draw_circle and pose_subscriber')
setup = PACKAGE / 'setup.py'
lines = ''.join('    ' + line for line in block_with('4-4', "'console_scripts': [").splitlines(True))
text, n = re.subn(r'^    entry_points=\{.*?^    \},\n', lambda _: lines, setup.read_text(encoding='utf-8'), flags=re.S | re.M)
if n != 1:
    sys.exit('setup.py looks different from what this script expects:\n' + setup.read_text(encoding='utf-8'))
setup.write_text(text, encoding='utf-8')
sh(build)

# ---- the usual mistakes. --symlink-install: a change counts without a new build, as the lesson says ---------------------
with_mistake('draw_circle.py', "'/turtle1/cmd_vel'", "'/turtle/cmd_vel'", 'Nothing arrives on /turtle1/cmd_vel')
with_mistake('draw_circle.py', 'rclpy.spin(node)', 'rclpy.spinn(node)', 'draw_circle stopped with a mistake: AttributeError')
with_mistake('draw_circle.py', 'msg.linear.x = 2.0', 'msg.linear.x = 0.0', 'The turtle does not drive')
with_mistake('draw_circle.py', 'msg.angular.z = 1.0', 'msg.angular.z = 0.0', 'The turtle drives straight ahead')
with_mistake('draw_circle.py', 'self.create_timer(0.5,', 'self.create_timer(2.5,', 'sends a command only every 2.5 seconds')
with_mistake('pose_subscriber.py', "'/turtle1/pose'", "'/turtle1/position'", 'pose_subscriber does not print where the turtle is')
with_mistake('pose_subscriber.py', 'msg.theta:.2f', 'msg.angle:.2f', "Its last line: AttributeError: 'Pose' object has no attribute 'angle'")
expect('the programs of the lesson', 'All 5 checks passed', passes=True)

# ---- every program that the lesson starts is there -----------------------------------------------------------------------
for package, program in sorted(programs('4-4')):
    if f'{package} {program}\n' not in sh(f'source ~/ros2_ws/install/setup.bash\nros2 pkg executables {package}'):
        wrong.append(f'the lesson runs {package} {program}, which is not there')

# ---- the desktop ------------------------------------------------------------------------------------------------------
sh('start-desktop')
page = urllib.request.urlopen('http://127.0.0.1:6080/', timeout=20).read().decode()
target = re.search(r'url=([^"]+)"', page).group(1).split('?')[0]
if b'noVNC' not in urllib.request.urlopen(f'http://127.0.0.1:6080/{target}', timeout=20).read():
    wrong.append('the page on port 6080')
s = socket.create_connection(('127.0.0.1', 6080), 20)      # what the page does next: ask for the screen
s.sendall(b'GET /websockify HTTP/1.1\r\nHost: 127.0.0.1\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Protocol: binary\r\nSec-WebSocket-Key: '
          + base64.b64encode(os.urandom(16)) + b'\r\n\r\n')
answer, end = b'', time.monotonic() + 20
while b'RFB 003' not in answer and time.monotonic() < end:
    answer += s.recv(4096)
s.close()
turtle = subprocess.Popen(['bash', '-c', 'source /opt/ros/lyrical/setup.bash && exec ros2 run turtlesim turtlesim_node'], env={**os.environ, 'DISPLAY': ':1'})
time.sleep(6)
if shutil.which('import'):          # ImageMagick, only on GitHub: a picture of the desktop, and how much of it is turtlesim's blue
    shot = os.environ.get('SCREENSHOT', '/tmp/desktop.png')
    subprocess.run(['import', '-display', ':1', '-window', 'root', shot], check=True)
    blue = subprocess.run(['convert', shot, '-fill', 'black', '+opaque', 'rgb(69,86,255)', '-fill', 'white', '-opaque', 'rgb(69,86,255)', '-format', '%[fx:w*h*mean]', 'info:'],
                          capture_output=True, text=True, check=True).stdout
    print(f'The turtle on the desktop: {float(blue):.0f} blue dots')
    if float(blue) < 150000:
        wrong.append('the turtle cannot be seen on the desktop')
if turtle.poll() is not None:
    wrong.append('turtlesim does not run on the desktop')
turtle.terminate()

if wrong:
    sys.exit('\nWRONG: ' + '; '.join(wrong))
print('\nThe lab works as the lesson says, and check.py names every mistake.')
