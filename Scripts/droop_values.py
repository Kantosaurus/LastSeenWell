"""Rewrite the face keys in LS_Droop. Headless-safe: it touches channels by name and needs no rig
hierarchy, unlike key_sequence.py's body pose.

Frames 0 -> DROOP_END: the right-sided droop grows from none to full as she types.
DROOP_END -> SLUMP_END: as she slumps to the floor her eyes half close.

UnrealEditor-Cmd LastSeenWell.uproject -run=pythonscript -script=Scripts/droop_values.py
"""
import re
import unreal

DROOP_END, SLUMP_END = 100, 175
# Central (stroke) facial palsy, right side: the lower face drops, the forehead is spared.
# The healthy left corner pulls a little, which is what makes the asymmetry read.
KEYS = {
    "CTRL_R_mouth_cornerDepress": [(0, 0.0), (DROOP_END, 1.0)],
    "CTRL_R_mouth_lowerLipDepress": [(0, 0.0), (DROOP_END, 0.55)],
    "CTRL_R_mouth_stretch": [(0, 0.0), (DROOP_END, 0.45)],
    "CTRL_R_mouth_corner.Y": [(0, 0.0), (DROOP_END, -0.8)],
    "CTRL_L_mouth_cornerPull": [(0, 0.0), (DROOP_END, 0.2)],
    "CTRL_C_jaw.Y": [(0, 0.0), (DROOP_END, 0.06), (SLUMP_END, 0.15)],
    "CTRL_R_eye_blink": [(0, 0.0), (DROOP_END, 0.25), (SLUMP_END, 0.8)],
    "CTRL_L_eye_blink": [(0, 0.0), (DROOP_END, 0.0), (SLUMP_END, 0.65)],
}

seq = unreal.load_asset("/Game/Prologue/LS_Droop")
face = next(p for p in unreal.ControlRigSequencerLibrary.get_control_rigs(seq)
            if p.control_rig.get_class().get_name() == "Face_ControlBoard_CtrlRig_C")
chans = {re.sub(r"_\d+$", "", str(c.get_name())): c for c in face.track.get_sections()[0].get_all_channels()}
for name, keys in KEYS.items():
    ch = chans[name]
    for k in ch.get_keys():
        ch.remove_key(k)
    for frame, value in keys:
        ch.add_key(unreal.FrameNumber(frame), value)
unreal.EditorAssetLibrary.save_asset("/Game/Prologue/LS_Droop")
print("face keyed:", ", ".join(f"{k}={v[-1][1]}" for k, v in KEYS.items()))
