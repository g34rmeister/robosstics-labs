# robOSStics labs

**Are you in the lab already?** Click into the terminal at the bottom, type `lab` and press Enter. It shows the address of the lab's desktop. The lesson tells you what to do, from section 02 on. Something does not work? Here is [help](4-4-turtlesim/README.md). No terminal? At the top left click ☰, then **Terminal**, then **New Terminal**.

These labs go with [robOSStics](https://g34rmeister.github.io/robotics.html), a free course in robotics and open source. You do them in your browser, with nothing to install. This is a test version with one lab:

| Lab | What you do | Start here |
|---|---|---|
| 4.4 Turtlesim | Drive a simulated robot, then write two ROS 2 programs in Python | [Lesson 4.4](https://g34rmeister.github.io/robotics-4-4.html#lab) |

## What you get

A small Linux computer at GitHub (a codespace) with ROS 2, an editor, a terminal and a desktop. You need a GitHub account and a laptop or desktop computer.

- **The first start takes about three minutes,** because the computer is put together for you. After that it takes about one.
- **A personal GitHub account has 60 free hours a month** for this, on the smallest machine ([GitHub's rules](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces)). Without a payment method on the account, the lab stops after that. With one, more hours can cost money.
- **Stop it when you are done,** at [github.com/codespaces](https://github.com/codespaces). There you can also delete it. GitHub [deletes it](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces) after 30 days without use, so download what you want to keep.

## On your own computer

With ROS 2 Lyrical installed ([lesson 4.3](https://g34rmeister.github.io/robotics-4-3.html)), get the files of a lab from the [downloads](https://github.com/g34rmeister/robosstics-labs/releases/tag/files) and follow its README.

## How the labs stay right

- The programs come from the lessons (`tools/code_from_lessons.py`), so lab and lesson show the same code.
- On every change and once a week, GitHub builds the lab, makes the package of the lesson in it, and runs the check. It also makes the usual mistakes on purpose, to see whether the check names them, and it opens a terminal and the desktop (`tools/do_lab_4_4.py`). GitHub's own editor page is tested by people only.

Something wrong or unclear? [Open an issue](https://github.com/g34rmeister/robosstics-labs/issues), or send a pull request. [This page](https://g34rmeister.github.io/robotics-how-to-contribute.html) shows how.

License: [Apache 2.0](LICENSE).
