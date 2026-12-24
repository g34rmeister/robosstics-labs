#!/usr/bin/env python3
"""Checks your work in the turtlesim lab (lesson 4.4 of robOSStics):

    python3 check.py

It looks at your workspace, ~/ros2_ws (or at another one: python3 check.py PATH). Then it starts a turtle of its own, which you
do not see, runs your two nodes with it, and says what works and what is still missing. It changes no files, and it leaves your
own windows and terminals alone.
"""
import math
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

PACKAGE = 'my_robot_controller'
WORKSPACE = Path(sys.argv[1] if len(sys.argv) > 1 else '~/ros2_ws').expanduser()

# A ROS 2 network of its own, so that the turtle of this check and yours never hear each other
os.environ['ROS_DOMAIN_ID'] = '44'
os.environ['ROS_AUTOMATIC_DISCOVERY_RANGE'] = 'LOCALHOST'


def ok(text):
    print('OK        ' + text, flush=True)


def not_yet(text, hint):
    print('NOT YET   ' + text)
    print('          ' + hint)
    sys.exit(1)


try:
    import rclpy
    from geometry_msgs.msg import Twist
    from turtlesim_msgs.msg import Pose
except ImportError:
    not_yet('ROS 2 is not loaded in this terminal.', 'Run: source /opt/ros/lyrical/setup.bash (lesson 4.3)')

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
    """What a program printed, without the lines in which "ros2 run" says how the program ended"""
    log.seek(0)
    return [line.strip() for line in log.read().splitlines() if line.strip() and not line.startswith('[ros2run]')]


def listen(node, seconds, until=lambda: False):
    end = time.monotonic() + seconds
    while time.monotonic() < end and not until():
        rclpy.spin_once(node, timeout_sec=0.05)


def check():
    # 1. The package
    source = WORKSPACE / 'src' / PACKAGE
    if not (source / 'package.xml').is_file():
        not_yet(f'There is no package {PACKAGE} in {WORKSPACE}/src.', 'Section 07 of the lesson creates it with "ros2 pkg create".')
    ok(f'The package {PACKAGE} is there.')

    # 2. Built, with two commands
    if not (WORKSPACE / 'install' / PACKAGE).is_dir():
        not_yet('The package is not built.', 'Section 10: cd ~/ros2_ws, then colcon build --symlink-install')
    listed = subprocess.run(['bash', '-c', f'source "{WORKSPACE}/install/setup.bash" && ros2 pkg executables {PACKAGE}'], capture_output=True, text=True).stdout
    missing = [name for name in ('draw_circle', 'pose_subscriber') if f'{PACKAGE} {name}\n' not in listed]
    if missing:
        not_yet(f'ROS 2 does not know the command{"s" if len(missing) > 1 else ""} ' + ' and '.join(missing) + '.',
                'Section 10: the lines under entry_points in setup.py. Then build again.')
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

    # 3. draw_circle sends speed commands
    log_path = Path(os.environ.get('TMPDIR', '/tmp')) / f'lab-check-{os.getpid()}.log'
    with open(log_path, 'w+', encoding='utf-8') as log:
        circle = start(f'ros2 run {PACKAGE} draw_circle', log)
        listen(node, 15, lambda: commands or circle.poll() is not None)
        if not commands:
            said = lines_of(log)
            if circle.poll() is not None and said:
                not_yet('draw_circle stopped with a mistake: ' + said[-1], 'Compare your file with section 08 of the lesson.')
            not_yet('Nothing arrives on /turtle1/cmd_vel from draw_circle.', 'Section 08: look at the topic name in create_publisher, and at the timer.')
    log_path.unlink(missing_ok=True)
    del poses[:]
    listen(node, 7)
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
    ok(f'The turtle drives a circle with a radius of about {way / abs(turned):.1f} meters.')

    # 5. pose_subscriber prints where it is
    with open(log_path, 'w+', encoding='utf-8') as log:
        reader = start(f'ros2 run {PACKAGE} pose_subscriber', log)
        listen(node, 6)
        stop(reader)
        lines = lines_of(log)
    log_path.unlink(missing_ok=True)

    def names_the_place(line):
        numbers = [float(n) for n in re.findall(r'-?\d+\.\d+', line)]
        return any(abs(a - p.x) < 0.1 and abs(b - p.y) < 0.1 for a, b in zip(numbers, numbers[1:]) for p in poses)

    if not any(names_the_place(line) for line in lines):
        last = lines[-1] if lines else 'nothing'
        not_yet('pose_subscriber does not print where the turtle is. Its last line: ' + last, 'Section 09: look at the topic name, the message type and the callback.')
    ok('pose_subscriber prints where the turtle is.')
    print('\nAll 5 checks passed. You built a ROS 2 package with two working nodes.\nNext: the "Try it" tasks at the end of the lesson.')


try:
    check()
finally:
    for process in started:
        if process.poll() is None:
            stop(process)
