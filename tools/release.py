"""The files attached to a GitHub release, for people who don't use build123d.

    out/release_1.1/snapshroom_1.1_M_L.3mf      the plate to try the release (tools/try_plate.py), for the slicer
    out/release_1.1/snapshroom_1.1_M_L.step     the same plate as STEP
    out/release_1.1/snapshroom_1.1_step.zip     M/ and L/: one STEP per printing angle (90, 45, 0, -45, -90),
                                                each with the three bodies of one joint, and a README.txt

    python tools/release.py

About a minute. Writes into a new folder per version and stops if a file there exists already: delete the folder
to make the files again.
"""

# %% Setup
import io
import sys
import zipfile
from pathlib import Path

from build123d import Compound, export_step

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:  # the folder with test_bodies.py and cad_tools.py
    sys.path.insert(0, str(HERE))
from cad_tools import export  # noqa: E402
from snapshroom import snapfit  # noqa: E402
from test_bodies import RELEASE, test_plate  # noqa: E402
from try_plate import NAME, VERSION  # noqa: E402

SIZES = ("M", "L")  # the finished ones
BETAS = (90, 45, 0, -45, -90)
OUT = HERE.parent / "out" / f"release_{VERSION}"

README = f"""SnapShroom {VERSION}: STEP files of the joints, for any CAD program
https://github.com/Ziemniaczenka/snapshroom

One file per size and printing angle beta: M/snapshroom_{VERSION}_M_45.step is size M, printed at 45.
Each file holds three bodies of one joint, already assembled:

    pin              add it to one part
    socket negative  subtract it from the other part: that makes the socket
    socket           the socket in a block with the thinnest walls: your part must hold at least this

The frame (the same in every file, in mm):
    origin   the pin's axis, on the face where the two parts touch
    Z        the way the pin goes in (into the socket's part)
    X        the way the arms bend

Print the socket's part with "up" along (0, cos beta, -sin beta) in this frame:
    90   opening up          0   opening sideways, Y up          -90  opening down, on the build plate
The socket is only right for its own angle. The pin is the same in every file,
and the same as in release 1.0: old pins fit these sockets.

Size M: 4 mm opening, pin 4.2 x 3.5 long. Size L: 6 mm opening, pin 6.2 x 3.6 long.
Tested in PETG, 0.4 mm nozzle, 0.2 mm layers. Not PLA: its arms break.
Leave at least 0.8 mm of wall around the socket.

Licensed under the Apache License 2.0.
"""


def joint_step(size: str, beta: float) -> bytes:
    joint = snapfit(size, beta)
    for body in (joint.pin, joint.socket_negative, joint.socket):
        if not body.is_valid:
            raise ValueError(f"{size} {beta}: {body.label} is not valid")
    joint.pin.label, joint.socket_negative.label, joint.socket.label = "pin", "socket negative", "socket"
    buf = io.BytesIO()
    export_step(Compound(label=f"snapshroom {VERSION} {size} {beta:g}", children=[joint.pin, joint.socket_negative, joint.socket]), buf)
    return buf.getvalue()


# %% Export
if __name__ == "__main__":
    plate, archive = OUT / NAME, OUT / f"snapshroom_{VERSION}_step.zip"
    there = [f for f in (plate.with_name(NAME + ".3mf"), plate.with_name(NAME + ".step"), archive) if f.exists()]
    if there:
        sys.exit(f"stopped, these exist already: {', '.join(f.name for f in there)}. Delete {OUT} to make them again.")
    OUT.mkdir(parents=True, exist_ok=True)
    export(test_plate(RELEASE), plate, formats=("step", "3mf"), tolerance=0.005)
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", README)
        for size in SIZES:
            for beta in BETAS:
                z.writestr(f"{size}/snapshroom_{VERSION}_{size}_{beta:g}.step", joint_step(size, beta))
                print(f"  {size} {beta:g}")
    print(f"written: {OUT}")
