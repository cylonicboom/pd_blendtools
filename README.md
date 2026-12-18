# Perfect Dark Blender Editor (Friends of Joanna fork)

A Blender add-on for editing Perfect Dark levels and models. It was written
by [rafccq](https://github.com/rafccq) ([rafccq/pd_blendtools](https://github.com/rafccq/pd_blendtools)).
This fork, on the `fojo` branch, carries the fixes the
[Friends of Joanna](https://github.com/cylonicboom/pd-friends-of-joanna) art
workflow relies on: importing from a mod's files without a ROM, export
fixes, UVs for new texture ids, and level import fixes. It is GPL-3, like
the original (see `LICENSE.txt`).

The artist guide is on the
[Friends of Joanna wiki](https://github.com/cylonicboom/pd-friends-of-joanna/wiki/Art-Start-Here).

## Install

Blender 4.2 or newer (these steps use 4.2's Add-ons menu; tested on
Blender 5.3). The steps are the same on Windows, Mac and Linux.

1. Go to this fork's
   [Releases](https://github.com/cylonicboom/pd_blendtools/releases) and,
   under the latest release's **Assets**, download
   `pd_blendtools_<version>.zip`. Don't use the green **Code > Download
   ZIP** button: that zip doesn't load ("No module named
   'pd_blendtools'").
2. If rafccq's original add-on is installed, remove it first: in **Edit >
   Preferences > Add-ons**, open **Perfect Dark Blender Editor**, click
   **Uninstall**, and restart Blender.
3. In Blender, go to **Edit > Preferences > Add-ons**.
4. Click the dropdown arrow at the top right and choose **Install from
   Disk**.
5. Pick the zip you downloaded. Don't unzip it first.
6. Tick **Perfect Dark Blender Editor** (type `Perfect Dark` in the search
   box to find it).

Open the 3D view's sidebar with **N**. A **PD Tools** tab should be there.

## Set up

In **Edit > Preferences > Add-ons**, click the arrow next to **Perfect Dark
Blender Editor** to open its settings:

- **Rom Path**: pick the ROM in your Friends of Joanna checkout's
  `basedir/data/` folder (for the US version, `pd.ntsc-final.z64`), then
  click **Load Rom**.
- **UVs for new texture ids**: leave it on **Friends of Joanna**.

Blender shows textures only in **Material Preview** shading (**Z** menu, or
the sphere buttons at the top right of the 3D view). In Solid shading models
are plain grey.

The rest is on the wiki:
[Setting up Blender and the add-on](https://github.com/cylonicboom/pd-friends-of-joanna/wiki/Setting-Up-Blender-And-The-Add-on).

## Updating

The add-on's own update check looks at this fork's releases. In its
settings, under **Updater Settings**, click **Check now**, then **Update
now** if there's a newer version, and restart Blender. Or download the new
zip and install it the same way as above.

<img width="1526" height="869" alt="bg1" src="https://github.com/user-attachments/assets/bc0d39c2-53c7-458e-8cb5-b6caf62fd9fc" />
<img width="1526" height="869" alt="model2" src="https://github.com/user-attachments/assets/8182d544-420f-4163-ab7f-8de3d7a2c107" />
<img width="1526" height="869" alt="model1" src="https://github.com/user-attachments/assets/cf78879f-3c27-4063-8c2a-e856f0f8cc7f" />

## For developers

To work on the add-on itself, run it from a clone. The folder Blender loads
must be named exactly `pd_blendtools`, because the add-on imports itself by
that name.

```sh
git clone -b fojo https://github.com/cylonicboom/pd_blendtools.git
```

Then link the clone into Blender's add-ons folder, changing `5.3` to your
Blender version:

```sh
# Mac
ln -s "$PWD/pd_blendtools" ~/Library/Application\ Support/Blender/5.3/scripts/addons/pd_blendtools
# Linux
ln -s "$PWD/pd_blendtools" ~/.config/blender/5.3/scripts/addons/pd_blendtools
```

```bat
:: Windows (Command Prompt; a junction needs no admin rights)
mklink /J "%APPDATA%\Blender Foundation\Blender\5.3\scripts\addons\pd_blendtools" "%CD%\pd_blendtools"
```

Create the `addons` folder first if it doesn't exist, then restart Blender
and tick the add-on. In a git checkout the update check only links to
Releases and never installs: update the clone with `git pull`.

Build the release zip (Python 3, standard library only, any OS):

```sh
python tools/build_zip.py            # dist/pd_blendtools_v<bl_info version>.zip
```

The zip has one top folder, `pd_blendtools/`, and leaves out
`blender_manifest.toml`: with the manifest, Blender 4.2+ installs the zip as
an extension under another package name, and the add-on doesn't load.

Check it installs and enables in a clean, headless Blender (the temp folder
keeps it out of your own Blender profile):

```sh
BLENDER_USER_RESOURCES=$(mktemp -d) blender -b --factory-startup \
    --python tools/smoke_test.py -- dist/pd_blendtools_v0.1.0.zip
```

To release, set the same version in `bl_info` (`__init__.py`) and
`blender_manifest.toml`, commit, and push a matching tag (`v0.1.0`).
`.github/workflows/release.yml` builds the zip, smoke-tests it and publishes
the release.
