# Setup: from zero to a working lab

You need three things on a Linux computer: **Docker**, **Containerlab** and **Python**.
Pick the path that matches your computer. Each path takes about 20 to 30 minutes, and everything is free.

| Your computer | Path |
|---------------|------|
| Windows 10 or 11 | [Path A: Windows with WSL2](#path-a-windows-with-wsl2) |
| Linux (Ubuntu, Debian) | [Path B: Linux](#path-b-linux) |
| Mac, Chromebook, or "I don't want to install anything" | [Path C: GitHub Codespaces](#path-c-github-codespaces-nothing-to-install) |

New words on this page:

- **Terminal:** a window where you type commands instead of clicking. Each command line on this page
  goes into the terminal; press Enter after each one.
- **Docker:** a program that runs **containers**. A container is a small, sealed-off box that runs one
  program, like one router, without needing a whole separate computer.
- **Containerlab:** a tool that reads a file describing a network (which routers, which cables) and
  builds it out of Docker containers.
- **Python / pytest:** Python is a programming language. pytest is a Python tool that runs tests and
  prints PASSED or FAILED for each one.
- **Git:** a program that saves every version of your files, so you can see what changed and undo it.
- **sudo:** "run this as administrator". Linux asks for your password the first time.

---

## Path A: Windows with WSL2

WSL2 (Windows Subsystem for Linux) gives you a real Linux computer inside Windows.

1. Click Start, type **PowerShell**, right-click it and choose **Run as administrator**. Type:

   ```powershell
   wsl --install -d Ubuntu-24.04
   ```

   Restart Windows when it asks. After the restart an Ubuntu window opens and asks you to pick a
   user name and password. Remember the password: `sudo` asks for it.

2. From now on, type everything in the **Ubuntu** window (Start menu, "Ubuntu"). Continue with
   [Path B](#path-b-linux) from step 1. Ubuntu inside WSL2 works exactly like a Linux computer.

**If this fails:** if `wsl --install` says virtualization is off, turn on "Virtualization"
(also called VT-x or SVM) in your computer's BIOS settings, then try again.

---

## Path B: Linux

1. **Update the list of available software and install the basics** (Git, Python, make, curl):

   ```bash
   sudo apt update
   sudo apt install -y git python3 python3-venv python3-pip make curl
   ```

2. **Install Docker** with Docker's official install script, then let your user run it:

   ```bash
   curl -fsSL https://get.docker.com | sudo sh
   sudo usermod -aG docker $USER
   ```

   Close the terminal and open a new one so the second command takes effect. Check it works:

   ```bash
   docker run --rm hello-world
   ```

   You should see `Hello from Docker!`.

   **If this fails:** if it says it cannot connect to the Docker daemon, start Docker with
   `sudo service docker start` and try again.

3. **Install Containerlab** with its official install script:

   ```bash
   bash -c "$(curl -sL https://get.containerlab.dev)"
   containerlab version
   ```

   You should see a big "containerlab" logo and a version number.

4. **Download this course** (this makes a folder with all the files) and go into it:

   ```bash
   git clone https://github.com/sareek/netdevops-pipeline-course.git
   cd netdevops-pipeline-course
   ```

5. **Make a Python workspace and install pytest.** A virtual environment (`.venv`) is a private folder
   of Python packages just for this course, so it can't break anything else on your computer:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

   Your prompt now starts with `(.venv)`. Each time you open a new terminal for this course, run
   `source .venv/bin/activate` again.

6. **Download the router software once** (about 240 MB):

   ```bash
   docker pull frrouting/frr:v8.4.1
   ```

You're ready. Go to [Day 1](lessons/day-01.md).

---

## Path C: GitHub Codespaces (nothing to install)

A Codespace is a Linux computer in the cloud that opens in your web browser, already set up for this
course. GitHub's free plan includes about 60 hours a month on the smallest (2-core) machine, which is
plenty for this course. Stop the Codespace when you finish so you don't use up hours.

1. Open the repo on GitHub.
2. Click the green **Code** button, then the **Codespaces** tab, then **Create codespace on main**.
3. Wait a few minutes while it installs Docker, Containerlab and pytest for you
   (the recipe is in `.devcontainer/devcontainer.json`).
4. A code editor opens with a terminal at the bottom. Run:

   ```bash
   docker pull frrouting/frr:v8.4.1
   ```

You're ready. Go to [Day 1](lessons/day-01.md).

**To stop it:** on github.com, go to **Your codespaces** (github.com/codespaces), click the three dots
next to it and choose **Stop codespace**.
