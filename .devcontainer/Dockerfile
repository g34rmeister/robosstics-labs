# The computer a lab runs on: the official ROS 2 Lyrical image (Ubuntu 26.04), plus turtlesim and a small desktop
# that a browser can show. GitHub Codespaces builds it when somebody opens a lab, and the checks on GitHub use it too.
FROM ros:lyrical-ros-base

# turtlesim and rqt_graph: what lesson 4.4 starts.
# tigervnc, novnc, openbox: a screen, the web page that shows it, and frames around the windows.
# openssh-server is only used by "gh codespace ssh".
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ros-lyrical-turtlesim ros-lyrical-rqt-graph \
      tigervnc-standalone-server novnc openbox \
      sudo nano less procps bash-completion openssh-server \
 && rm -rf /var/lib/apt/lists/*

# A normal user who may use sudo, as on a computer of your own. ROS 2 is loaded in every new terminal (lesson 4.3).
RUN (id ubuntu >/dev/null 2>&1 || useradd --create-home --shell /bin/bash --uid 1000 ubuntu) \
 && echo 'ubuntu ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ubuntu \
 && echo 'source /opt/ros/lyrical/setup.bash' >> /home/ubuntu/.bashrc

# The page on port 6080: straight to the desktop, scaled to the window
RUN mkdir -p /opt/desktop && cp -rL /usr/share/novnc/. /opt/desktop/
COPY desktop/index.html /opt/desktop/index.html
COPY desktop/start-desktop /usr/local/bin/start-desktop
RUN chmod 755 /usr/local/bin/start-desktop
