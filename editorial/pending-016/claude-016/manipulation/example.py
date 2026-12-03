# Three synthetic manipulation calculations (all numbers made up):
# 1) pick-and-place keyframes from frame transforms, 2) a quasi-static meter stick
# sliding on two fingers, 3) contact-mode check of a dynamic grasp.
import numpy as np


def pose(x, y, z, yaw_deg):
    c, s = np.cos(np.radians(yaw_deg)), np.sin(np.radians(yaw_deg))
    T = np.eye(4)
    T[:3, :3] = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
    T[:3, 3] = [x, y, z]
    return T


def describe(T):
    yaw = np.degrees(np.arctan2(T[1, 0], T[0, 0]))
    return f"({T[0, 3]:+.3f}, {T[1, 3]:+.3f}, {T[2, 3]:+.3f}) yaw {yaw:+7.2f}"


print("1) Pick and place by composing transforms (top-down yaw, heights in z)")
X_WG0 = pose(0.00, 0.40, 0.40, 0)        # gripper start
X_WO = pose(0.50, 0.10, 0.02, 30)        # object pose from (idealised) perception
X_WOd = pose(0.20, -0.30, 0.02, -60)     # desired object pose
X_OGgrasp = pose(0.00, 0.00, 0.05, 90)   # grasp pose measured from the object
X_GgraspGpre = pose(0.00, 0.00, 0.15, 0) # pregrasp: 0.15 m above the grasp pose

key = {}
key["initial"] = X_WG0
key["prepick"] = X_WO @ X_OGgrasp @ X_GgraspGpre
key["pick"] = X_WO @ X_OGgrasp
key["postpick"] = key["prepick"]
key["preplace"] = X_WOd @ X_OGgrasp @ X_GgraspGpre
key["place"] = X_WOd @ X_OGgrasp
key["postplace"] = key["preplace"]

k = 10.0  # seconds per metre for the long moves
t = {"initial": 0.0}
t["prepick"] = k * np.linalg.norm(key["prepick"][:3, 3] - key["initial"][:3, 3])
t["pick"] = t["prepick"] + 2.0
t["pick_closed"] = t["pick"] + 2.0          # gripper closes, hand still
t["postpick"] = t["pick_closed"] + 2.0
t["preplace"] = t["postpick"] + k * np.linalg.norm(key["preplace"][:3, 3] - key["postpick"][:3, 3])
t["place"] = t["preplace"] + 2.0
t["place_open"] = t["place"] + 2.0          # gripper opens, hand still
t["postplace"] = t["place_open"] + 2.0
for name in ["initial", "prepick", "pick", "postpick", "preplace", "place", "postplace"]:
    print(f"   {name:9s} t = {t[name]:6.2f} s   X_WG = {describe(key[name])}")
print(f"   gripper closed at t = {t['pick_closed']:.2f} s, opened at t = {t['place_open']:.2f} s")

X_GO = np.linalg.inv(key["pick"]) @ X_WO  # constant while the gripper is closed
X_WO_final = key["place"] @ X_GO
print("   object pose after release:", describe(X_WO_final))
print("   matches the desired pose to 1e-12:", bool(np.abs(X_WO_final - X_WOd).max() < 1e-12))
X_WO_bad = pose(0.51, 0.10, 0.02, 33)   # perception off by 1 cm and 3 degrees
print("   if the real object sat at", describe(X_WO_bad), "the open-loop plan leaves it at",
      describe(key["place"] @ np.linalg.inv(key["pick"]) @ X_WO_bad))

print("\n2) Meter stick on two fingers, quasi-static, equal friction at both fingers")
xL, xR0, c = 0.10, 0.60, 0.50   # world positions (m): left finger, right finger, stick COM
step = 0.001
rows = []
s = 0.0
mode = ""
while True:
    xR = xR0 - s
    NL = (xR - c) / (xR - xL)    # normal forces as fractions of the weight m g
    NR = (c - xL) / (xR - xL)
    rows.append((s, xR, c, NL, NR, mode))
    if xR - xL <= 1e-9 + step:
        break
    s = round(s + step, 6)
    xR_new = xR0 - s
    mid = 0.5 * (xL + xR_new)
    if NR > NL + 1e-12:          # right finger carries more weight: stick moves with it
        c_new = c - step
        mode = "S_l R"
        if c_new <= mid:         # COM reaches the midpoint: both contacts slide
            c_new, mode = mid, "S_l S_r"
    elif NL > NR + 1e-12:
        c_new, mode = c, "R S_r"
    else:
        c_new, mode = mid, "S_l S_r"
    c = c_new
for s_, xR, c_, NL, NR, m_ in rows:
    if round(s_ * 1000) in (0, 100, 200, 299, 300, 301, 400, 490):
        print(f"   right finger moved {s_:.3f} m: xR = {xR:.3f}, COM = {c_:.3f}, "
              f"N_L = {NL:.3f} mg, N_R = {NR:.3f} mg, mode {m_ or '-'}")
inside = all(xL - 1e-9 <= c_ <= xR + 1e-9 for _, xR, c_, _, _, _ in rows)
print("   COM stayed between the fingers at every step:", inside)

print("\n3) Dynamic grasp (planar wrenches (m_z, f_x, f_y)), lower finger mu = 1, upper mu = 0")
g, m = 9.81, 1.0
F1 = np.array([-4.0, -1.0, 1.0]) / np.sqrt(2)
F2 = np.array([-2.0, 1.0, 1.0]) / np.sqrt(2)
F3 = np.array([1.0, -1.0, 0.0])
A = np.column_stack([F1, F2, F3])
for ax_g in (0.0, -0.5, -1.0, -2.0, -3.0, -5.0, -6.0):
    ax = ax_g * g
    kk = np.linalg.solve(A, np.array([0.0, m * ax, 0.0]) - np.array([0.0, 0.0, -m * g]))
    feas = bool(np.all(kk >= -1e-9))
    print(f"   fingers accelerate a_x = {ax_g:+.1f} g: k = {np.round(kk, 3) + 0.0}, "
          f"block sticks (RR) consistent: {feas}")
k_formula = lambda ax: np.array([-(ax + g) * m / (2 * np.sqrt(2)),
                                 (ax + 5 * g) * m / (2 * np.sqrt(2)),
                                 -(ax - 3 * g) * m / 2])
ax = -2.0 * g
kk = np.linalg.solve(A, np.array([0.0, m * ax, m * g]))
print("   closed form equals the linear solve at a_x = -2 g (1e-9):",
      bool(np.abs(kk - k_formula(ax)).max() < 1e-9))
