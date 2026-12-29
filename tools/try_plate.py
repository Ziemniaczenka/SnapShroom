"""Try SnapShroom before you use it: the release's joints on one build plate, ready for the slicer.

Two blocks, M and L, each with five sockets: opening up (beta 90) on top, 45 on the upper chamfer, 0 in front,
-45 on the lower chamfer, -90 underneath. Beside each block two pins, marked with the size. Print it as it
lies, without supports, in PETG with 0.2 mm layers, then click a pin into each socket and pull it out again.

    python tools/try_plate.py              writes out/snapshroom_1.1_M_L.3mf and .step
    python tools/try_plate.py some/folder  writes them there

About half a minute. An export overwrites files of the same name: save your slicer project under another one.
"""

# %% Setup
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:  # the folder with test_bodies.py and cad_tools.py
    sys.path.insert(0, str(HERE))
from cad_tools import export  # noqa: E402
from test_bodies import RELEASE, test_plate  # noqa: E402

VERSION = "1.1"  # the release's, in the names of its files
NAME = f"snapshroom_{VERSION}_M_L"


# %% Export
if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else HERE.parent / "out"
    folder.mkdir(parents=True, exist_ok=True)
    plate = test_plate(RELEASE)
    export(plate, folder / NAME, formats=("step", "3mf"), tolerance=0.005)
    print(f"written: {folder / NAME}.3mf and .step")
