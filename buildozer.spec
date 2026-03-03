[app]

title = Face Recognition
package.name = facerecapp
package.domain = org.facerec.app
version = 1.0

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt

requirements = python3,kivy,requests,Pillow

android.permissions = INTERNET, READ_EXTERNAL_STORAGE

android.accept_sdk_license = True
android.api = 31
android.minapi = 21
android.target_sdk = 31
android.ndk = 25b
android.sdk = 30
android.archs = arm64-v8a
android.enable_androidx = True
android.gradle_dependencies = 'androidx.core:core:1.7.0'

p4a.branch = develop

[buildozer]

log_level = 2
