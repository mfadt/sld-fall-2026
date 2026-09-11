# Using Antigravity in SLDs-LLMs

This guide covers how to get the most out of Google Antigravity for your coursework in **PSAM 5600 B: Small Linux Devices, Large Language Models**.

Antigravity is a powerful agentic AI coding assistant that can read your codebase, write files, and execute commands in your terminal. Because this course requires you to learn the underlying Linux and Git mechanics, here are the best practices for collaborating with your agent.

## 0. Installation and Licensing

Before collaborating with Antigravity, you need to install it and sign in. The account you use determines the capabilities available to you:

* **Installation:** Install the [Antigravity](https://antigravity.google.com) application and [CLI](https://antigravity.google/docs/remote-control#install-remote-control-headless-daemon) into your setup. Upon your first run, you will be prompted to authenticate.
* **Personal Google Account:** You can sign in with a standard personal Google account. This provides access to base-tier models which are completely free and fully sufficient for the "copy-and-read" loops and basic scripts required by the course.
* **Standard @newschool.edu Account:** Signing in with your university account works similarly to a personal account, but keeps your coursework tied to your academic identity.
* **Scholarship Pro License (@newschool.edu):** If you successfully requested an AI license scholarship through the DT program director (as mentioned in the course syllabus), you **must** log in with that specific `@newschool.edu` account. This unlocks Pro-tier models (like Gemini Pro) with much larger context windows—invaluable when debugging massive Linux kernel logs, writing complex C drivers, or running Antigravity over large codebases.

## 1. Directing the Agent (Don't let it drive blind)

Antigravity has access to a terminal sandbox and can run commands for you. However, **you are the pilot**. The core skill graded in this course is your ability to harness the model toward your objectives.
* **Ask for explanations:** Before asking Antigravity to run a complex Linux command (like modifying kernel drivers, configuring `systemd`, or setting up your Oracle cloud node), ask it to explain what the command does.
* **One step at a time:** Avoid asking for a massive, multi-step deployment in one prompt. Break your tasks down (e.g., "Let's first test the SSH connection," then "Now let's write the `udev` rule").
* **Paste exact errors:** If a command fails on your physical device, paste the exact terminal output into the chat. The copy-and-read loop is critical for debugging embedded systems.

## 2. Managing the Physical vs. Virtual Divide

Antigravity runs on your local machine (or cloud workspace). It **cannot** physically plug in your Raspberry Pi, flash your SD card, or natively jump onto an isolated local network without your help.
* **The Bridge:** You will often need to act as the "hands and eyes." If you are working on your embedded ARM device, you may need to SSH into it from the terminal where Antigravity is running, or manually copy-paste scripts that Antigravity writes over to the device.

## 3. The Required Git Ritual (and Attribution)

This course requires all code to be attributed to the AI model used, and nothing goes to `main` without a Pull Request.
* **Attribution:** Antigravity can run Git commands for you. Instruct it to include the `Co-Authored-By:` trailer naming the Gemini model on your git commits. (See [ATTRIBUTION.md](../ATTRIBUTION.md) for policy details).
* **Pull Requests:** Antigravity can help you create branches, commit work, and draft your PR descriptions. Remember, never push to `main` directly!

## 4. Documentation and Repository Maintenance

A significant portion of your project grade (25%) relies on your repository structure, particularly the README and GitHub Release. 
* As you build out your semester project in your personal repository, have Antigravity periodically review your work. It can help you draft a README that clearly explains what your device does, includes setup instructions, and documents "known behaviors" (what's broken), which is considered a strength in this course. 

## 5. Use the Source

Antigravity is highly capable of reading documentation. If you get stuck on a specific piece of middleware (like `ETK`), ask Antigravity to use its research skills to read the upstream source code or documentation to find the answer.
