# What you are working on

This repo lives on the student's laptop. You run here, on the laptop. The thing we
build runs on a small Linux device (a Raspberry Pi, or any Linux device the student can
SSH into). You never run on the device; you reach it over SSH.

The student is new to the terminal, git and Linux. Keep explanations short and plain.

## The device

- It answers to `ssh pi`. That name is set up in the laptop's SSH config, so never ask
  for an address, a password or a port. If `ssh pi` fails, stop and show the student
  the exact error.
- It has Python 3. Use the standard library only. Install nothing on the device, and
  do not use `sudo` there.
- Our files on the device go in `~/first-build/`. Nowhere else.

## How to work

1. Write and change files **here, in this repo**. This copy is the real one.
2. Make the folder on the device, if it is not there yet: `ssh pi 'mkdir -p ~/first-build'`
3. Copy files over: `scp <file> pi:first-build/`
4. Run them **on the device**: `ssh pi 'python3 ~/first-build/<file>'`
5. Show the student the device's real output, word for word. Never guess or invent
   output. If something fails, show the error, fix the file here, copy it again, and
   run it again.

Never edit files on the device by hand (no `nano`, `sed` or `cat >` over SSH). If a file
on the device is wrong, fix it here and copy it again.

Before running each command, say in one sentence what it does.

## Git

Do not commit or push unless the student asks. If you commit, end the message with a
`Co-Authored-By:` trailer naming your model.
