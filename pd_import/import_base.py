"""Number offsets for importing a level into a scene that already holds one.

A level file numbers its rooms, portals, tiles, waypoints and waypoint
groups from the start. Import two levels into one scene and those numbers
repeat: the scene's room table is keyed by room number, so the second
level's rooms replace the first's there; waypoints find the first level's
'Set NN' group by name; and the exporters, which write room numbers and
waypoint ids as they find them, see each number twice.

So each import starts its numbers after whatever the scene already has.
An empty scene gives offsets of zero and the import is what it always was.

The room offset is only moved by an import that brings a BG file. Tiles,
pads and setup imported later on their own belong to the rooms of the last
BG import, and reuse its offset from the scene.
"""

import bpy

import pd_blendprops as pdprops
from utils import pd_utils as pdu

KEY_ROOMS = 'pd_import_room_base'
KEY_SERIAL = 'pd_import_serial'

rooms = 0       # added to every room number in the files
portals = 0     # added to portal numbers (names only: export goes by order)
tiles = 0       # added to tile numbers (names only)
waypoints = 0   # added to waypoint ids
waygroups = 0   # added to waypoint group numbers
covers = 0      # added to cover pad numbers (names only)


def _objects(collname):
    return pdu.kind_objects(collname)


def _count(collname, pdtype=None):
    return sum(1 for o in _objects(collname) if pdtype is None or pdu.pdtype(o) == pdtype)


def begin(scn, with_bg, with_setup, with_tiles):
    """Work out this import's offsets from what the scene holds now."""
    global rooms, portals, tiles, waypoints, waygroups, covers

    # this import's collections come after those of the imports before it
    serial = scn.get(KEY_SERIAL, 0) + 1
    scn[KEY_SERIAL] = serial
    pdu.import_serial = serial

    if with_bg:
        rooms = max((o.pd_room.roomnum for o in _objects('Rooms')
                     if o.pd_obj.type == pdprops.PD_OBJTYPE_ROOM), default=0)
        scn[KEY_ROOMS] = rooms
        portals = _count('Portals')
    else:
        rooms = scn.get(KEY_ROOMS, 0)
        portals = 0

    tiles = _count('Tiles') if with_tiles else 0

    waypoints = waygroups = covers = 0
    if with_setup:
        wps = [o for o in _objects('Waypoints') if pdu.pdtype(o) == pdprops.PD_OBJTYPE_WAYPOINT]
        waypoints = 1 + max((o.pd_waypoint.id for o in wps), default=-1)
        # the exporter numbers groups by their order, so count them
        waygroups = sum(1 for o in _objects('Waypoints') if o.parent is None)
        covers = _count('Cover Pads')

    if any((rooms, portals, tiles, waypoints, waygroups, covers)):
        print(f'LV_IMPORT into a scene that already has a level: rooms +{rooms}, '
              f'portals +{portals}, tiles +{tiles}, waypoints +{waypoints}, '
              f'waypoint groups +{waygroups}, cover pads +{covers}')


# a pad's room field is ten bits, and a pad with no room has them all set
PAD_NOROOM = 0x3ff

def room(roomnum):
    """A room number from a file, as this scene numbers it.

    Room 0 is no room, and so is a pad's 0x3ff: both stay as they are.
    """
    if roomnum <= 0 or roomnum >= PAD_NOROOM: return roomnum
    return roomnum + rooms
