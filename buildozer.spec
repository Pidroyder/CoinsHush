[app]

title = CoinsHush
package.name = coinshush
package.domain = org.pidroyder

source.dir = app
source.include_exts = py,kv,sqlite3,jpg,jpeg,png
source.exclude_dirs = tests,__pycache__
version = 1.0
icon.filename = images/icon.png
presplash.filename = images/presplash.png

requirements = python3,kivy==2.3.1,kivymd==2.0.0,materialyoucolor==3.1.0,materialshapes==0.3,asynckivy==0.6.4,asyncgui==0.6.3,pillow

orientation = portrait
fullscreen = 0
android.soft_input_mode = adjustResize
android.presplash_color = #000000

android.permissions = INTERNET
android.api = 35
android.minapi = 21
android.accept_sdk_license = True
android.archs = arm64-v8a
android.build_tools_version = 38.0.0-rc1
android.release_artifact = apk

[buildozer]

log_level = 2
warn_on_root = 1
