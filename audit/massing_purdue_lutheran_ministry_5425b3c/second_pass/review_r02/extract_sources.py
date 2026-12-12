"""Copy the committed primary evidence into the review without changing the worktree."""
import shutil
import subprocess
from pathlib import Path

out = Path(__file__).resolve().parent / "sources"
sources = {
    "D1_lidar_2018_roof_planes_and_zones.jpg": "efd32ed5d3eb13bb77a7033088436e218f4c7ed9",
    "A1_igio_2013_3in_ortho_and_shadow_grid.jpg": "e04d49acec8222537ee8fd84bd9fbb8c6a8b3bad",
    "A2_igio_2018_2023_and_esri_z20_comparison.jpg": "2015644b6fb8003586b3d927d43d82260ab4a929",
    "P2_plm_live_front_steps_group_2025.jpg": "2f87fc937b1f3e3c9689f4e0e3e2732a285d23a3",
    "P3_plm_live_rebranded_logo_2025.jpg": "8adf50ee3ab73d55caaeea3ff4f7f13304d53e23",
    "streetview_Ss1pkaQoKLWinLtzPWBBxA_yaw90.jpg": "8f24f6961194a7b39fbd37c9d8a79c3ddb393ac2",
    "streetview_f_8SoJLQYfaU5IqFa12efw_yaw0.jpg": "0d439e8bbd85debb6ae5e06bf01a90f21b34363c",
    "streetview_p96xZR5Qx7JJ1MCKPoKlpQ_yaw0.jpg": "52ee090818632c31134a79bae4a6e7f9c5201ce5",
    "plm_house_archived_2024.jpg": "0d7ad5b59ec371fd3d29dd14e6ae52a4e21ef787",
    "source_register.json": "6c2c6ad41fa22a1f1436164f4896fc2f3f230b83",
    "viewpoint_log.json": "1d8ebb573915d04b8b05a85356d7e5f1b9293be1",
}
p = subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
for filename, digest in sources.items():
    p.stdin.write(f"{digest}\n".encode())
    p.stdin.flush()
    header = p.stdout.readline().split()
    assert header[1] == b"blob"
    (out / filename).write_bytes(p.stdout.read(int(header[2])))
    assert p.stdout.read(1) == b"\n"
p.stdin.close()
assert p.wait() == 0
for img in out.parents[1].glob("*.jpg"):
    shutil.copyfile(img, out / img.name)
