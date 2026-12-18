"""Install and enable a built add-on zip in a clean Blender, headless.

    BLENDER_USER_RESOURCES=$(mktemp -d) \
        blender -b --factory-startup --python tools/smoke_test.py -- dist/pd_blendtools_v0.1.0.zip

Run it with a throwaway BLENDER_USER_RESOURCES: it installs into whatever
user profile Blender is using. Exits non-zero if the install, the enable,
or the add-on's operators and panels are missing. The caller should also
fail on any "Traceback" in Blender's output, since Blender prints some
register errors without failing the operator.
"""

import os
import sys
import traceback

import bpy


def fail(msg):
    print(f"SMOKE FAIL: {msg}")
    sys.stdout.flush()
    os._exit(1)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(argv) != 1:
        fail("usage: blender -b --python tools/smoke_test.py -- <zip>")
    zip_path = os.path.abspath(argv[0])

    if not os.environ.get("BLENDER_USER_RESOURCES"):
        fail("set BLENDER_USER_RESOURCES to a temp folder; this installs into it")

    try:
        bpy.ops.preferences.addon_install(filepath=zip_path)
        bpy.ops.preferences.addon_enable(module="pd_blendtools")
    except Exception:
        traceback.print_exc()
        fail("install or enable raised")

    if "pd_blendtools" not in bpy.context.preferences.addons:
        fail("pd_blendtools is not enabled")

    ops = [o for o in dir(bpy.ops.pdtools) if not o.startswith("_")]
    panels = [n for n in dir(bpy.types) if n.startswith("PDTOOLS_PT")]
    print(f"SMOKE: Blender {bpy.app.version_string}, "
          f"{len(ops)} pdtools operators, {len(panels)} panels")
    if not ops or not panels:
        fail("no pdtools operators or panels registered")

    print("SMOKE OK")


main()
