import subprocess, os
d=os.path.dirname(os.path.abspath(__file__))
for g in ("ext","int","cut"):
    env=dict(os.environ, GROUP=g)
    subprocess.Popen(["/bin/bash","-c",f"cd {d} && /Applications/Blender.app/Contents/MacOS/Blender -b -P render_probes_r02.py < /dev/null > render_{g}.log 2>&1"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=env)
