[app]

title = CoinsHush
package.name = coinshush
package.domain = org.pidroyder

source.dir = app
source.include_exts = py,kv,sqlite3
source.exclude_dirs = tests,__pycache__

version = 1.0
requirements = python3,kivy==2.3.1,kivymd==v2.0.0

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 35
android.minapi = 21
android.archs = arm64-v8a

[buildozer]

log_level = 2
warn_on_root = 1
