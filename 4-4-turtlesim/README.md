# Lab 4.4: Turtlesim

[Lesson 4.4 of robOSStics](https://g34rmeister.github.io/robotics-4-4.html) is your guide: it has every step. This page helps when something is unclear.

## In the browser lab

- **The addresses of the lab:** type `lab` in the terminal and press Enter.
- **You do not see the turtle:** it is on the lab's desktop, a page of its own. `lab` shows the address.
- **The desktop's page is gray, or it cannot connect:** type `lab` again, reload the page, and start turtlesim again.
- **The turtle does not follow the arrow keys:** click into the terminal where `turtle_teleop_key` runs. The keys do not work in the turtle's window.
- **A command does nothing:** another program still runs in that terminal. Press Ctrl+C to end it, or open another terminal with the **+** above it. The list at the right leads back to the others.
- **Pasting does nothing:** in the terminal, press Ctrl+Shift+V (on a Mac: Cmd+V).
- **`Package 'my_robot_controller' not found`:** type `source ~/ros2_ws/install/setup.bash` in this terminal. Each new terminal needs it.
- **`ros2 node list` shows nothing:** run it again. The first time, it sometimes answers too early.
- **The window of `rqt_graph` is empty:** press the refresh button at its top left.
- **There is no terminal:** at the top left click ☰, then **Terminal**, then **New Terminal**.
- **Where your files are:** in the gray folder `4-4-turtlesim/ros2_ws` in the list on the left. They exist only on this computer at GitHub. To keep one, right-click it and choose **Download**.
- **Start over:** open a new terminal, type `rm -rf ~/ros2_ws/*`, then `lab`. This deletes your programs.
- **Stop:** press Ctrl+C (also on a Mac) in every terminal, then stop the lab at [github.com/codespaces](https://github.com/codespaces). While a program prints in an open tab, the lab can run on for up to 12 hours.
- **Finished?** Delete the codespace on the same page. A stopped one still uses your free storage. GitHub deletes it after 30 days without use.
- **Your free hours are used up:** go on next month, or install ROS 2 on a computer of your own ([lesson 4.3](https://g34rmeister.github.io/robotics-4-3.html)).

## On your own computer

You need ROS 2 Lyrical on Linux, or in WSL on Windows ([lesson 4.3](https://g34rmeister.github.io/robotics-4-3.html)). Do the lesson, then run `python3 check.py` in this folder. It looks at your workspace `~/ros2_ws`. The programs of the lesson are in the folder [`code`](code), if you want to compare.
