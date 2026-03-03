[app]

# (str) Title of your application
title = Face Recognition

# (str) Package name
package.name = facerecapp

# (str) Package domain
package.domain = org.facerec.app

# (str) Source code where the main.py lives
source.dir = .

# (list) Source files to include
source.include_exts = py,png,jpg,kv,atlas,txt

# (list) Requirements - ¡MUY IMPORTANTE!
requirements = python3,kivy,requests,Pillow

# (list) Permissions for Android
android.permissions = INTERNET

# (int) Android API to use
android.api = 31

# (int) Minimum API required
android.minapi = 21

# (int) Target SDK version
android.target_sdk = 31

# (str) Android NDK version
android.ndk = 25b

# (bool) Accept SDK license - ¡CLAVE!
android.accept_sdk_license = True

# (list) Android architectures
android.archs = arm64-v8a

# (bool) Enable AndroidX
android.enable_androidx = True

[buildozer]

# (int) Log level
log_level = 2
