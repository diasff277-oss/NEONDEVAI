[app]
title = NEONDEVAI
package.name = neondevai
package.domain = org.neondevai

source.dir = .
source.include_exts = py,kv,png,jpg,atlas

version = 1.0.0
requirements = python3,kivy==2.3.0

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 33
android.minapi = 23

android.sdk_path = /usr/local/lib/android/sdk
android.ndk_path = /home/runner/.buildozer/android/platform/android-ndk-r28c

android.build_tools_version = 35.0.0
android.skip_update = False

[buildozer]
log_level = 2
warn_on_root = 1
