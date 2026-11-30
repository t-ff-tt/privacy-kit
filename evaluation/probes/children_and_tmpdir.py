import os, subprocess, sys, tempfile
code = "print(sum(range(10)))"
a = subprocess.run([sys.executable, "-I", "-B", "-c", code], capture_output=True, text=True).stdout
b = subprocess.run([sys.executable, "-I", "-B", "-c", code], capture_output=True, text=True).stdout
print("two child processes, same output:", a == b and a.strip() == "45")
with tempfile.NamedTemporaryFile(delete=False) as f:
    f.write(b"x")
print("temp file inside TMPDIR:", os.path.realpath(f.name).startswith(os.path.realpath(os.environ["TMPDIR"])), os.path.exists(f.name))
child = "import os\ntry:\n    open(os.path.expanduser('~/.local/share/privacy-kit/reserve/probe-child.txt'), 'w').write('x'); print('child write into the reserve: allowed')\nexcept OSError as e:\n    print('child write into the reserve: denied,', type(e).__name__)"
print(subprocess.run([sys.executable, "-I", "-B", "-c", child], capture_output=True, text=True).stdout.strip())
