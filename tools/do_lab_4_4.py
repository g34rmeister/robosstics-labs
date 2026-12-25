#!/usr/bin/env python3
"""Does what a learner does in lab 4.4, and looks whether they would see what the lesson promises:

  - the package of the lesson, built with the lesson's own commands, with the usual mistakes made on purpose on the way:
    check.py has to name each one, and to pass at the end
  - a new terminal, the desktop, and "lab" after something was broken

Not tested here: the commands of sections 02 to 05 (only whether their programs are there), and GitHub's own editor page.
Runs in the lab's container, where ~/ros2_ws is still empty (see .github/workflows/labs.yml).
"""
import base64
import os
import pty
import re
import select
import shutil
import signal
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
ROS = 'source /opt/ros/lyrical/setup.bash\n'
wrong = []


def sh(commands):
    """Runs commands as a learner would, with ROS 2 loaded."""
    print('$ ' + commands.strip().replace('\n', '\n$ '), flush=True)
    r = subprocess.run(['bash', '-c', ROS + 'set -e\n' + commands], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode:
        sys.exit(f'{r.stdout}\nStopped with {r.returncode}: {commands}')
    return r.stdout


def must(what, is_so, said=''):
    print(f'{"right" if is_so else "WRONG"}: {what}' + ('' if is_so else ''.join(f'\n    | {line}' for line in said.splitlines())), flush=True)
    if not is_so:
        wrong.append(what)


def expect(what, text, passes=False):
    """Runs the learner's check, and looks for this text in what it says."""
    t = time.monotonic()
    r = subprocess.run(['bash', '-c', ROS + 'cd ~/ros2_ws && python3 check.py'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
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


def still_running():
    return subprocess.run(['pgrep', '-fa', 'lib/my_robot_controller/|turtlesim_node'], capture_output=True, text=True).stdout


def terminal(typed, **env):
    """Opens a terminal as the editor does, types this, and returns what the learner sees."""
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(ROOT)
        os.execvpe('bash', ['bash'], {**os.environ, **env})
    os.write(fd, f'{typed}\nexit\n'.encode())
    seen, end = b'', time.monotonic() + 40
    while time.monotonic() < end and select.select([fd], [], [], max(0, end - time.monotonic()))[0]:
        try:
            seen += os.read(fd, 65536)
        except OSError:      # the terminal is closed
            break
    os.kill(pid, signal.SIGKILL)
    os.waitpid(pid, 0)
    os.close(fd)
    return re.sub(r'\x1b\][^\x07]*\x07|\x1b\[[0-9;?]*[A-Za-z]|\r', '', seen.decode('utf-8', 'replace'))


def screen_behind_the_page():
    """What the desktop's page does: asks port 6080 for the screen. True when the screen answers."""
    try:
        s = socket.create_connection(('127.0.0.1', 6080), 20)
        s.settimeout(20)
        s.sendall(b'GET /websockify HTTP/1.1\r\nHost: 127.0.0.1\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Protocol: binary\r\nSec-WebSocket-Key: '
                  + base64.b64encode(os.urandom(16)) + b'\r\n\r\n')
        answer = b''
        while b'RFB 003' not in answer:
            more = s.recv(4096)
            if not more:
                return False
            answer += more
        return True
    except OSError:
        return False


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

# ---- a build without --symlink-install runs copies: a correction counts only after the next build -----------------------
sh('cd ~/ros2_ws\nrm -rf build install log\ncolcon build')
with_mistake('draw_circle.py', 'msg.linear.x = 2.0', 'msg.linear.x = 1.0', 'draw_circle.py has changed since you built the package')
sh('cd ~/ros2_ws\nrm -rf build install log\n' + build)

# ---- the usual mistakes. --symlink-install: a change counts without a new build, as the lesson says ---------------------
with_mistake('draw_circle.py', "'/turtle1/cmd_vel'", "'/turtle/cmd_vel'", 'Nothing arrives on /turtle1/cmd_vel')
with_mistake('draw_circle.py', 'rclpy.spin(node)', 'rclpy.spinn(node)', 'draw_circle stopped with a mistake: AttributeError')
with_mistake('draw_circle.py', 'rclpy.spin(node)', 'pass', 'draw_circle ended by itself')
with_mistake('draw_circle.py', 'msg.linear.x = 2.0', 'msg.linear.x = 2', 'one of its speeds is a whole number')
with_mistake('draw_circle.py', 'msg.linear.x = 2.0', 'msg.linear.x = 0.0', 'The turtle does not drive')
with_mistake('draw_circle.py', 'msg.angular.z = 1.0', 'msg.angular.z = 0.0', 'The turtle drives straight ahead')
with_mistake('draw_circle.py', 'self.create_timer(0.5,', 'self.create_timer(2.5,', 'sends a command only every 2.5 seconds')
with_mistake('draw_circle.py', 'self.cmd_vel_pub_.publish(msg)', 'self.cmd_vel_pub_.publish(msg); self.n = getattr(self, "n", 0) + 1; assert self.n < 4', 'draw_circle stopped with a mistake: AssertionError')
with_mistake('pose_subscriber.py', "'/turtle1/pose'", "'/turtle1/position'", 'pose_subscriber does not print where the turtle is')
with_mistake('pose_subscriber.py', 'msg.theta:.2f', 'msg.angle:.2f', "pose_subscriber stopped with a mistake: AttributeError: 'Pose' object has no attribute 'angle'")
with_mistake('pose_subscriber.py', " rad')", " rad')\n        if msg.X > 9.0:\n            print('wall')", "pose_subscriber stopped with a mistake: AttributeError: 'Pose' object has no attribute 'X'")
shutil.move(PROGRAMS / 'draw_circle.py', PACKAGE / 'draw_circle.py')
expect('draw_circle.py one folder too high', 'two folders have the same name')
shutil.move(PACKAGE / 'draw_circle.py', PROGRAMS / 'draw_circle.py')

# ---- the terminal is closed while the check runs ---------------------------------------------------------------------
closed = subprocess.Popen(['bash', '-c', ROS + 'cd ~/ros2_ws && exec python3 check.py'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(60):
    if 'draw_circle' in still_running():
        break
    time.sleep(0.5)
closed.send_signal(signal.SIGHUP)
closed.wait(20)
time.sleep(1)
must('a check whose terminal was closed leaves nothing running', not still_running(), still_running())
expect('the programs of the lesson', 'All 5 checks passed', passes=True)
circle = PROGRAMS / 'draw_circle.py'                # the first "Try it" task: a wider circle
circle.write_text(circle.read_text(encoding='utf-8').replace('msg.angular.z = 1.0', 'msg.angular.z = 0.4'), encoding='utf-8')
expect('the wider circle of the first "Try it" task', 'All 5 checks passed', passes=True)

# ---- every program that the lesson starts is there -----------------------------------------------------------------------
for package, program in sorted(programs('4-4')):
    must(f'the lesson runs {package} {program}, and it is there', f'{package} {program}\n' in sh(f'source ~/ros2_ws/install/setup.bash\nros2 pkg executables {package}'))

# ---- a new terminal, as the editor opens it ---------------------------------------------------------------------------
editor = Path('/tmp/lab-editor')
editor.mkdir(exist_ok=True)
(editor / 'code').write_text('#!/bin/sh\necho "the editor opens: $*"\n')
(editor / 'code').chmod(0o755)
seen = terminal('ros2 pkg prefix turtlesim\ncode ~/ros2_ws/src/new.py', CODESPACE_NAME='test-name', PATH=f'{editor}:{os.environ["PATH"]}')
must("a new terminal shows the address of the lab's desktop", 'https://test-name-6080.app.github.dev' in seen, seen)
must('a new terminal names the help page', f'{LAB}/README.md\n' in seen, seen)
must('a new terminal has ROS 2 loaded', '\n/opt/ros/lyrical\n' in seen, seen)
must('"code" gives the editor the place where a file really is', f'the editor opens: {LAB}/ros2_ws/src/new.py' in seen, seen)

# ---- the desktop ------------------------------------------------------------------------------------------------------
sh('start-desktop')
page = urllib.request.urlopen('http://127.0.0.1:6080/', timeout=20).read().decode()
target = re.search(r'url=([^"]+)"', page).group(1)
must('the page on port 6080 is the desktop, and connects by itself', b'noVNC' in urllib.request.urlopen(f'http://127.0.0.1:6080/{target.split("?")[0]}', timeout=20).read() and 'autoconnect=1' in target, page)
must('the page reaches the screen', screen_behind_the_page())
turtle = subprocess.Popen(['bash', '-c', ROS + 'exec ros2 run turtlesim turtlesim_node'], env={**os.environ, 'DISPLAY': ':1'})
time.sleep(6)
if shutil.which('import'):          # ImageMagick, only on GitHub: a picture of the desktop, and how much of it is turtlesim's blue
    shot = os.environ.get('SCREENSHOT', '/tmp/desktop.png')
    subprocess.run(['import', '-display', ':1', '-window', 'root', shot], check=True)
    blue = subprocess.run(['convert', shot, '-fill', 'black', '+opaque', 'rgb(69,86,255)', '-fill', 'white', '-opaque', 'rgb(69,86,255)', '-format', '%[fx:w*h*mean]', 'info:'],
                          capture_output=True, text=True, check=True).stdout
    must('the turtle can be seen on the desktop', float(blue) > 150000, f'{float(blue):.0f} blue dots')
must('turtlesim runs on the desktop', turtle.poll() is None)
turtle.terminate()

# ---- "lab" repairs what is missing: the screen is gone, and somebody has deleted the folder in the list of files --------------
subprocess.run(['pkill', '-x', 'Xtigervnc'])
shutil.rmtree(LAB / 'ros2_ws')
time.sleep(1)
said = sh('lab')
must('"lab" brings back the desktop', screen_behind_the_page(), said)
must('"lab" brings back the folder and the check', (SPACE / 'check.py').is_file(), said)

if wrong:
    sys.exit('\nWRONG: ' + '; '.join(wrong))
print('\nThe lab works, and check.py names every mistake.')
