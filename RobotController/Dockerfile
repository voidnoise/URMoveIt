# ------------------------------------------
# 1. Base Image (VNC + XFCE)
# ------------------------------------------
FROM accetto/ubuntu-vnc-xfce-g3:24.04

ENV ROS_VER="jazzy"

# Add build arguments for user/group IDs
ARG HOST_UID=1000
ARG HOST_GID=1000

ENV DEBIAN_FRONTEND=noninteractive
USER root

# ------------------------------------------
# 2. Match Host UID/GID
# ------------------------------------------
# Force the existing 'headless' user (from the base image)
# to match the host's UID/GID.
RUN \
    # Check if a group with HOST_GID already exists.
    if getent group ${HOST_GID} >/dev/null 2>&1; then \
        # GID exists, find its name.
        EXISTING_GROUP_NAME=$(getent group ${HOST_GID} | cut -d: -f1); \
        # Change the existing group's GID to a temporary one.
        groupmod -g 9999 ${EXISTING_GROUP_NAME}; \
    fi && \
    # Now, it's safe to change the headless group's GID.
    groupmod -g ${HOST_GID} headless && \
    usermod -u ${HOST_UID} -g ${HOST_GID} headless

# ------------------------------------------
# 2. Essential tools, SSH, and Python
# ------------------------------------------
RUN apt-get update && apt-get install -y \
    curl \
    gnupg \
    lsb-release \
    git \
    iproute2 \
    iputils-ping \
    socat \
    xterm \
    openssh-server \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*


RUN apt-get update && apt-get install -y software-properties-common \
    && add-apt-repository universe \
    && apt-get update


# Install ROS build tools (colcon, rosdep) safely without upgrading system pip
RUN python3 -m pip install colcon-common-extensions rosdep --break-system-packages



# ------------------------------------------
# 3. SSH setup
# ------------------------------------------
RUN mkdir /run/sshd && \
    ssh-keygen -A && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    echo "headless:password" | chpasswd && \
    echo "headless ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/headless-nopasswd

# Download and install ROS 2 apt source in one RUN
RUN ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest \
        | grep -F "tag_name" | awk -F\" '{print $4}') && \
    UBUNTU_CODENAME=$(. /etc/os-release && echo ${UBUNTU_CODENAME:-${VERSION_CODENAME}}) && \
    curl -L -o /tmp/ros2-apt-source.deb \
        "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.${UBUNTU_CODENAME}_all.deb" && \
    dpkg -i /tmp/ros2-apt-source.deb && \
    rm /tmp/ros2-apt-source.deb && \
    apt-get update


RUN apt-get update && apt-get install -y \
    ros-jazzy-desktop \
    ros-jazzy-moveit \
    ros-jazzy-rviz2 \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------
# 5. Python alternatives
# ------------------------------------------
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3 1

# ------------------------------------------
# 6. Initialize rosdep
# ------------------------------------------
RUN rosdep init && rosdep update --rosdistro jazzy

# ------------------------------------------
# 7. Install ros2_control CLI tools
# ------------------------------------------
RUN apt-get update && apt-get install -y \
    python3-colcon-common-extensions \
    ros-jazzy-ros2-control \
    ros-jazzy-ros2-controllers \
    ros-jazzy-xacro \
    ros-jazzy-joint-state-publisher \
    ros-jazzy-urdf \
    ros-jazzy-urdf-launch \
    ros-jazzy-moveit-py \
    ros-jazzy-ur \
    ros-jazzy-ur-msgs \
    ros-jazzy-ur-client-library \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------
# 8. Setup ROS2 workspace
# ------------------------------------------
WORKDIR /home/headless/ros2_ws/src

# ------------------------------------------
# 10. Build workspace
# ------------------------------------------
RUN . /opt/ros/jazzy/setup.sh && colcon build --symlink-install --parallel-workers 2

# ------------------------------------------
# 11. Source workspace automatically
# ------------------------------------------
RUN echo "source /opt/ros/jazzy/setup.bash" >> /home/headless/.bashrc
# RUN echo "source /home/headless/ros2_ws/install/setup.bash" >> /home/headless/.bashrc
RUN echo "source /opt/ros/jazzy/setup.bash" >> /etc/profile.d/ros.sh
# RUN echo "source /home/headless/ros2_ws/install/setup.bash" >> /etc/profile.d/ros.sh

# ------------------------------------------
# 12. Additional Python packages
# ------------------------------------------
RUN pip install --break-system-packages paho-mqtt scipy

# ------------------------------------------
# 13. Enable SSH in startup
# ------------------------------------------
RUN echo "/usr/sbin/sshd -D &" >> /dockerstartup/startup.sh

# ------------------------------------------
# 14. Permissions fix
# ------------------------------------------
RUN chown -R headless:headless /home/headless /dockerstartup

# ------------------------------------------
# 15. Entrypoint
# ------------------------------------------
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

USER headless
CMD ["/entrypoint.sh"]
