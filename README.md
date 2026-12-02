# IPTV Car 1.0 (3) for iOS arm64

This recipient package contains the 119 ordered Release objects used to link the app, the original three static FFmpeg 9.0.2 libraries, matching FFmpeg source, build configuration, dependency notices and the app resources for a personal relink. The upstream source has no app-specific patches. FFmpeg is copyright its contributors and is licensed under LGPL 2.1. You may modify the app for your own use and reverse engineer it to debug those modifications. The full licence is in ffmpeg/COPYING.LGPLv2.1.

Use Xcode 27.2 (27B52), the iPhoneOS SDK and Python 3.12 or later. Run these commands from the package directory, choosing empty output directories outside it.

    shasum -a 256 -c SHA256SUMS
    python3 relink.py ../original
    python3 ffmpeg/rebuild-library.py iphoneos-arm64 ../ffmpeg-work

To change FFmpeg, edit the extracted source in ../ffmpeg-work/ffmpeg-9.0.2. Build and install your modifications in the same configured slice, then replace the three archives in the app link.

    make -C ../ffmpeg-work/iphoneos-arm64 -j4
    make -C ../ffmpeg-work/iphoneos-arm64 install
    python3 relink.py ../modified --libraries ../ffmpeg-work/install/lib
    mkdir '../IPTV Car.app'
    cp -R resources/. '../IPTV Car.app/'
    cp '../modified/IPTV Car' '../IPTV Car.app/IPTV Car'

For a personal device installation, use an iOS development signing identity and a matching device provisioning profile issued for your bundle ID. Set CFBundleIdentifier in the copied Info.plist to that ID. Embed your profile at embedded.mobileprovision and sign the completed app with entitlements permitted by that profile. CarPlay requires the corresponding Apple capability. Optional crash reporting requires your own matching GoogleService-Info.plist before signing. Keep reporting off when testing without it. Inspect the signature with codesign --verify --deep --strict before installing the signed bundle through Xcode or devicectl.

proof/relinks.json records the original and modified arm64 links. The original matches the archived executable's machine-code section. The modified libavformat contains a marker added to demux.c. Link inputs, notices and resources are enumerated in SHA256SUMS, which excludes itself.
