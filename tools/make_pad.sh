#!/bin/sh
# Builds the iPad app. Without Xcode as a Catalyst app that runs on this Mac (build/pad/microjet); XCODE=1: for a real iPad (needs Xcode and its iOS SDK).
# Then e.g. MICROJET_VIEW=1376x1032 tools/gpu.sh 100 ./build/pad/microjet --root "$PWD" --uitest tests/scripts/pad_fly.txt
set -e; cd "$(dirname "$0")/.."; J=${J:-4}; PATH="$PWD/.venv/bin:$PATH"
if [ -n "$XCODE" ]; then T=arm64-apple-ios18.0; S=$(xcrun --sdk iphoneos --show-sdk-path); O=build/ipad; else T=arm64-apple-ios18.0-macabi; S=$(xcrun --show-sdk-path); O=build/pad; fi
F="-target $T -isysroot $S"; case $T in *macabi) F="$F -iframework $S/System/iOSSupport/System/Library/Frameworks";; esac
if [ ! -f $O/jsbsim/src/libJSBSim.a ]; then cmake -S third_party/jsbsim -B $O/jsbsim -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DBUILD_PYTHON_MODULE=OFF -DBUILD_DOCS=OFF -DCMAKE_OSX_SYSROOT="" -DCMAKE_CXX_FLAGS="-O2 -fno-math-errno $F" -DCMAKE_C_FLAGS="$F" -DCMAKE_C_COMPILER_WORKS=1 -DCMAKE_CXX_COMPILER_WORKS=1 > $O.jsbsim.log 2>&1 || { tail -5 $O.jsbsim.log; exit 1; }; nice ninja -C $O/jsbsim -j$J libJSBSim >> $O.jsbsim.log 2>&1 || nice ninja -C $O/jsbsim -j$J src/libJSBSim.a >> $O.jsbsim.log 2>&1 || { tail -5 $O.jsbsim.log; exit 1; }; fi
cmake -S . -B $O -G Ninja -DSKY_PAD=ON -DPAD_TARGET=$T -DPAD_SDK="$S" -DCMAKE_OSX_SYSROOT="" -DJSB_LIB="$PWD/$O/jsbsim/src/libJSBSim.a" -DCMAKE_CXX_COMPILER_WORKS=1 -DCMAKE_OBJCXX_COMPILER_WORKS=1 > $O.cmake.log 2>&1 || { tail -5 $O.cmake.log; exit 1; }
nice ninja -C $O -j$J microjet
if [ -z "$XCODE" ]; then A="$O/MicroJet iPad.app"; mkdir -p "$A/Contents/MacOS"; cp $O/microjet "$A/Contents/MacOS/microjet"; cp src/pad/Info.plist "$A/Contents/Info.plist"; R="$A/Contents/Resources"
else A=$O/MicroJet.app; mkdir -p $A; cp $O/microjet $A/microjet; cp src/pad/Info.plist $A/Info.plist; R=$A; fi
mkdir -p "$R/render/shaders"; cp src/render/ShaderTypes.h "$R/render/"; cp src/render/shaders/* "$R/render/shaders/"   # the shaders belong to the program, not to the data
for i in 76x76@2x:152 83.5x83.5@2x:167; do sips -z ${i#*:} ${i#*:} assets/icon/icon.png --out "$R/AppIcon${i%:*}~ipad.png" >/dev/null; done
for i in 2:120 3:180; do sips -z ${i#*:} ${i#*:} assets/icon/icon.png --out "$R/AppIcon60x60@${i%:*}x.png" >/dev/null; done
codesign --force --sign - "$A" 2>/dev/null; echo "built $A"
