# Lab 4.4: Turtlesim

This lab goes with [lesson 4.4 of robOSStics](https://g34rmeister.github.io/robotics-4-4.html). You drive a simulated robot, look at how its programs talk to each other, and write two programs of your own. Keep the lesson open beside the lab: it has every command and says why.

## In your browser (GitHub Codespaces)

ROS 2, turtlesim and the build tool are installed already, so you can skip lesson 4.3.

- **Terminal:** below this text. The **+** at its top right opens another one, and ROS 2 is loaded in each.
- **Desktop:** the turtle's window opens there, not here. It opens in a tab beside this one. If it does not, type `lab` in the terminal and open the link to the desktop.

## Steps

1. **Start the turtle** and look at it on the desktop. ([Section 02](https://g34rmeister.github.io/robotics-4-4.html#section-2))
   ```bash
   ros2 run turtlesim turtlesim_node
   ```
2. **Drive it** from a second terminal, with the arrow keys.
   ```bash
   ros2 run turtlesim turtle_teleop_key
   ```
3. **Look behind the window:** list nodes and topics, watch the messages, and send one yourself. ([Section 03](https://g34rmeister.github.io/robotics-4-4.html#section-3))
4. **Add a second turtle** and drive it. ([Sections 04](https://g34rmeister.github.io/robotics-4-4.html#section-4) and [05](https://g34rmeister.github.io/robotics-4-4.html#section-5))
5. **Write your package** with two programs, build it and run it. ([Sections 06](https://g34rmeister.github.io/robotics-4-4.html#section-6) to [10](https://g34rmeister.github.io/robotics-4-4.html#section-10)) Your workspace `~/ros2_ws` is the folder `4-4-turtlesim/ros2_ws` in the file list on the left. The programs are in the folder [`code`](code) too, if you would rather copy than type.
6. **See your own graph,** while turtlesim and both programs run. Press the refresh button at the top left of the window.
   ```bash
   ros2 run rqt_graph rqt_graph
   ```
7. **Check your work:**
   ```bash
   cd ~/ros2_ws
   python3 check.py
   ```
   It runs your two programs with a turtle of its own and says what works and what is missing.

## On your own computer

You need ROS 2 Lyrical (lesson 4.3). Run `python3 check.py` in this folder instead of the last command.

## When something does not work

- **The desktop page is gray or does not answer:** run `start-desktop` in a terminal, then reload the page. Some browsers block it in the editor; the link from `lab` opens it in a tab of its own.
- **`ros2: command not found`:** open a new terminal.
- **Stop when you are done:** at [github.com/codespaces](https://github.com/codespaces), so that it uses none of your free hours. It also stops by itself after 30 minutes without you. You can go on there later; GitHub deletes it after 30 days without use.
