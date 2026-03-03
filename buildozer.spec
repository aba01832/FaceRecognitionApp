[app]
title = Face Recognition
package.name = facerecapp
package.domain = org.facerec.app
version = 1.0
source.dir = .
requirements = python3,kivy,requests,Pillow
android.permissions = INTERNET
android.api = 31
android.minapi = 21
android.target_sdk = 31
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a

[buildozer]
log_level = 2
