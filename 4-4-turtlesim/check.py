#!/usr/bin/env python3
"""Checks your work in the turtlesim lab (lesson 4.4 of robOSStics):

    python3 check.py

It looks at your workspace, ~/ros2_ws (or at another one: python3 check.py PATH). Then it starts a turtle of its own, which you
do not see, runs your two nodes with it, and says what works and what is still missing. It changes no files, and it leaves your
own windows and terminals alone. It takes about half a minute.
"""
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PACKAGE = 'my_robot_controller'
WORKSPACE = Path(sys.argv[1] if len(sys.argv) > 1 else '~/ros2_ws').expanduser()
SOURCE = WORKSPACE / 'src' / PACKAGE
PROGRAMS = SOURCE / PACKAGE

# A ROS 2 network of its own, and another one for each run, so that the turtle of this check never hears yours or an earlier check
os.environ['ROS_DOMAIN_ID'] = str(1 + os.getpid() % 100)
os.environ['ROS_AUTOMATIC_DISCOVERY_RANGE'] = 'LOCALHOST'


def ok(text):
    print('OK        ' + text, flush=True)


def not_yet(text, hint):
    print('NOT YET   ' + text)
    print('          ' + hint)
    sys.exit(1)


if os.name == 'nt':
    not_yet('This check needs Linux.', 'On Windows, run it in WSL (lesson 4.3).')
try:
    import rclpy
    from geometry_msgs.msg import Twist
except ImportError:
    not_yet('ROS 2 is not loaded in this terminal.', 'Run: source /opt/ros/lyrical/setup.bash (lesson 4.3)')
try:
    from turtlesim_msgs.msg import Pose
except ImportError:
    release = os.environ.get('ROS_DISTRO', '')
    if release and release != 'lyrical':
        not_yet(f'This check is for ROS 2 Lyrical. This terminal has ROS 2 {release.capitalize()}.', 'Turtlesim has other message types there (section 03 of the lesson).')
    not_yet('Turtlesim is not installed.', 'Run: sudo apt install ros-lyrical-turtlesim (section 02)')

started = []


def start(command, log=subprocess.DEVNULL, **env):
    """Runs a command with your workspace loaded, in the background. stop() ends it and everything it started."""
    setup = WORKSPACE / 'install' / 'setup.bash'
    p = subprocess.Popen(['bash', '-c', f'source "{setup}" && exec {command}'], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                         text=True, start_new_session=True, env={**os.environ, **env})
    started.append(p)
    return p


def stop(p):
    for sig, wait in ((signal.SIGINT, 3), (signal.SIGKILL, 3)):
        try:
            os.killpg(p.pid, sig)
        except ProcessLookupError:
            pass
        try:
            p.wait(wait)
            return
        except subprocess.TimeoutExpired:
            continue


def lines_of(log):
    """What a program has printed so far, without the lines in which "ros2 run" says how it ended. (pread leaves the place alone at which the program writes on.)"""
    text = os.pread(log.fileno(), os.fstat(log.fileno()).st_size, 0).decode('utf-8', 'replace')
    return [line.strip() for line in text.splitlines() if line.strip() and not line.startswith('[ros2run]')]


def ended(name, section, log):
    """One of your programs has ended, but it should run until somebody stops it. Its last line mostly says why."""
    last = (lines_of(log) or [''])[-1]
    if 'PyFloat_Check' in last:
        not_yet(f'{name} stopped: one of its speeds is a whole number.', 'Write every speed with a decimal point: 2.0 instead of 2.')
    if 'No module named' in last and PACKAGE in last:
        not_yet(f'{name}: ROS 2 does not find the file.', f'It belongs here: {PROGRAMS}/{name}.py (two folders have the same name). Then build again (section 10).')
    if not last or last.startswith('['):      # it has printed its normal lines, and no mistake
        not_yet(f'{name} ended by itself.', f'Section {section}: rclpy.spin(node) keeps it running.')
    not_yet(f'{name} stopped with a mistake: {last}', f'Compare your file with section {section} of the lesson.')


def listen(node, seconds, until=lambda: False):
    end = time.monotonic() + seconds
    while time.monotonic() < end and not until():
        rclpy.spin_once(node, timeout_sec=0.05)


def check():
    # 1. The package
    if not (SOURCE / 'package.xml').is_file():
        not_yet(f'There is no package {PACKAGE} in {WORKSPACE}/src.', 'Section 07 of the lesson creates it with "ros2 pkg create".')
    ok(f'The package {PACKAGE} is there.')

    # 2. Built, with two commands, and not changed since
    if not (WORKSPACE / 'install' / PACKAGE).is_dir():
        not_yet('The package is not built.', 'Section 10: cd ~/ros2_ws, then colcon build --symlink-install')
    listed = subprocess.run(['bash', '-c', f'source "{WORKSPACE}/install/setup.bash" && ros2 pkg executables {PACKAGE}'], capture_output=True, text=True).stdout
    missing = [name for name in ('draw_circle', 'pose_subscriber') if f'{PACKAGE} {name}\n' not in listed]
    if missing:
        not_yet(f'ROS 2 does not know the command{"s" if len(missing) > 1 else ""} ' + ' and '.join(missing) + '.',
                'Section 10: the lines under entry_points in setup.py. Then build again.')
    for name in ('draw_circle', 'pose_subscriber'):      # without --symlink-install, a copy of each program runs
        for copy in (WORKSPACE / 'install' / PACKAGE).glob(f'lib/python*/site-packages/{PACKAGE}/{name}.py'):
            if (PROGRAMS / copy.name).is_file() and copy.read_bytes() != (PROGRAMS / copy.name).read_bytes():
                not_yet(f'{name}.py has changed since you built the package.', 'Build again: cd ~/ros2_ws, then colcon build --symlink-install')
    ok('It is built, and ROS 2 knows draw_circle and pose_subscriber.')

    # A turtle for this check
    rclpy.init()
    node = rclpy.create_node('lab_check')
    poses, commands = [], []
    node.create_subscription(Pose, '/turtle1/pose', poses.append, 50)
    node.create_subscription(Twist, '/turtle1/cmd_vel', lambda m: commands.append((time.monotonic(), m)), 50)
    start('ros2 run turtlesim turtlesim_node', QT_QPA_PLATFORM='offscreen')
    listen(node, 30, lambda: poses)
    if not poses:
        not_yet('The turtle for this check did not start.', 'Does "ros2 run turtlesim turtlesim_node" work in a terminal? (Section 02)')

    # 3. draw_circle sends speed commands, and goes on
    with tempfile.TemporaryFile() as log:
        circle = start(f'ros2 run {PACKAGE} draw_circle', log)
        listen(node, 15, lambda: commands or circle.poll() is not None)
        if circle.poll() is None and not commands:
            not_yet('Nothing arrives on /turtle1/cmd_vel from draw_circle.', 'Section 08: look at the topic name in create_publisher, and at the timer.')
        del poses[:]
        listen(node, 7, lambda: circle.poll() is not None)
        if circle.poll() is not None:
            ended('draw_circle', '08', log)
    times = [t for t, _ in commands]
    longest = max((b - a for a, b in zip(times, times[1:])), default=7)
    if longest > 1:
        not_yet(f'draw_circle sends a command only every {longest:.1f} seconds.', 'Turtlesim stops a turtle after one second without a command. Section 08 uses a timer of 0.5 s.')
    ok(f'draw_circle sends a speed command {(len(times) - 1) / (times[-1] - times[0]):.0f} times a second.')

    # 4. The turtle drives a circle
    way = sum(math.hypot(b.x - a.x, b.y - a.y) for a, b in zip(poses, poses[1:]))
    turned = sum(math.remainder(b.theta - a.theta, 2 * math.pi) for a, b in zip(poses, poses[1:]))
    if way < 0.5:
        not_yet('The turtle does not drive.', 'Section 08: msg.linear.x is its forward speed.')
    if abs(turned) < 0.5:
        not_yet('The turtle drives straight ahead.', 'Section 08: msg.angular.z is its turning rate. It must not be 0.')
    ok('The turtle drives in a circle.')

    # 5. pose_subscriber prints where it is, and goes on
    def names_the_place(line):
        numbers = [float(n) for n in re.findall(r'-?\d+\.\d+', line)]
        return any(abs(a - p.x) < 0.1 and abs(b - p.y) < 0.1 for a, b in zip(numbers, numbers[1:]) for p in poses)

    with tempfile.TemporaryFile() as log:
        reader, end, found = start(f'ros2 run {PACKAGE} pose_subscriber', log, PYTHONUNBUFFERED='1'), time.monotonic() + 15, False
        while not found and time.monotonic() < end and reader.poll() is None:
            listen(node, 1)
            found = any(names_the_place(line) for line in lines_of(log)[-200:])
        listen(node, 1)
        if reader.poll() is not None:
            ended('pose_subscriber', '09', log)
        lines = lines_of(log)
    if not found:
        not_yet('pose_subscriber does not print where the turtle is. Its last line: ' + (lines[-1] if lines else 'nothing'),
                'Section 09: look at the topic name, the message type and the callback.')
    ok('pose_subscriber prints where the turtle is.')
    print('\nAll 5 checks passed. You built a ROS 2 package with two working nodes.\nNext: the "Try it" tasks at the end of the lesson.')
    if os.environ.get('CODESPACE_NAME'):
        print('When you are done: press Ctrl+C in every terminal, then stop the lab at https://github.com/codespaces')


if hasattr(signal, 'SIGHUP'):
    signal.signal(signal.SIGHUP, lambda *_: sys.exit(1))      # the terminal was closed: end the programs below too
try:
    check()
except KeyboardInterrupt:
    print('\nStopped before the end.')
finally:
    for process in started:
        if process.poll() is None:
            stop(process)
