import bpy
from pd_blendtools import addon_updater_ops

from utils import pd_utils as pdu

ENUM_UV_STYLE = [
    ('fojo', 'Friends of Joanna',
     'Every texture id gets UVs from its own texture size, as the Friends of Joanna modloader reads them'),
    ('extended', 'Extended textures',
     'Texture ids above 3503 get UVs at a fixed scale of 16, as the plugin did before'),
]

ENUM_LOG_LEVEL = [
    ('info', 'Info', 'Info'),
    ('debug', 'Debug', 'Debug'),
    ('error', 'Error', 'Error'),
]

@addon_updater_ops.make_annotations
class PD_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    rompath: bpy.props.StringProperty(
        name="Rom Path",
        description="Path to a valid Perfect Dark Rom",
        default='',
    )

    log_level: bpy.props.EnumProperty(name='log_level', items=ENUM_LOG_LEVEL, default='error')

    uv_style: bpy.props.EnumProperty(
        name='UV Style',
        description='How exported models and levels write UVs for texture ids above 3503',
        items=ENUM_UV_STYLE,
        default='fojo',
    )


    # ######### ADDON UPDATER #########
    auto_check_update = bpy.props.BoolProperty(
        name="Auto-check for Update",
        description="If enabled, auto-check for updates using an interval",
        default=False)

    updater_interval_months = bpy.props.IntProperty(
        name='Months',
        description="Number of months between checking for updates",
        default=0,
        min=0)

    updater_interval_days = bpy.props.IntProperty(
        name='Days',
        description="Number of days between checking for updates",
        default=7,
        min=0,
        max=31)

    updater_interval_hours = bpy.props.IntProperty(
        name='Hours',
        description="Number of hours between checking for updates",
        default=0,
        min=0,
        max=23)

    updater_interval_minutes = bpy.props.IntProperty(
        name='Minutes',
        description="Number of minutes between checking for updates",
        default=0,
        min=0,
        max=59)
    # ####################################

    def draw(self, context):
        row = self.layout.row().split(factor=.8)

        addon_updater_ops.check_for_update_background()

        row.prop(self, "rompath")
        row.operator("pdtools.load_rom")

        row = self.layout.row().split(factor=0.4)
        row.label(text='Log Level:')
        row = row.row()
        row.prop(self, 'log_level', text='Log Level', expand=True)

        row = self.layout.row().split(factor=0.4)
        row.label(text='UVs for new texture ids:')
        row = row.row()
        row.prop(self, 'uv_style', text='UV Style', expand=True)

        addon_updater_ops.update_settings_ui(self, context)
        addon_updater_ops.update_notice_box_ui(self, context)

def addon_prefs():
    addon = bpy.context.preferences.addons.get(__package__, None)
    if not addon:
        print(f'ERROR: addon not found: {__package__}')
        return None

    return addon.preferences

def rompath():
    prefs = addon_prefs()
    if not prefs: return

    return prefs.rompath

def set_rompath(rompath):
    prefs = addon_prefs()
    if not prefs: return

    prefs.rompath = rompath

def log_level():
    prefs = addon_prefs()
    if not prefs: return

    return prefs.log_level

def uv_style():
    prefs = addon_prefs()
    if not prefs: return 'fojo'

    return prefs.uv_style

def tex_extended(texid, max_pd):
    # whether this texture id takes the fixed-scale UV path
    return texid > max_pd and uv_style() == 'extended'
