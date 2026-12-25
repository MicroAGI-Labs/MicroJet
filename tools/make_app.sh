#!/bin/sh
# Builds MicroJet.app next to the data/, aircraft/ and src/ folders (the app reads them from there).
set -e
cd "$(dirname "$0")/.."
.venv/bin/ninja -C build/main -j6 microjet
A=MicroJet.app; mkdir -p $A/Contents/MacOS $A/Contents/Resources
cp build/main/microjet $A/Contents/MacOS/MicroJet
.venv/bin/python - <<'P'
import os,subprocess
from PIL import Image,ImageDraw,ImageFilter
src='assets/icon/icon.png'; im=Image.open(src).convert('RGB').resize((824,824),Image.LANCZOS); S=4; m=Image.new('L',(824*S,)*2,0); ImageDraw.Draw(m).rounded_rectangle((0,0,824*S-1,824*S-1),185*S,fill=255); m=m.resize((824,824),Image.LANCZOS)
c=Image.new('RGBA',(1024,1024),(0,0,0,0)); sh=Image.new('RGBA',(1024,1024),(0,0,0,0)); sh.paste((0,0,0,110),(100,112),m); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); c.paste(im,(100,100),m)
d='build/icon.iconset'; os.makedirs(d,exist_ok=True)
for n in(16,32,128,256,512):
    c.resize((n,n),Image.LANCZOS).save(f'{d}/icon_{n}x{n}.png'); c.resize((2*n,2*n),Image.LANCZOS).save(f'{d}/icon_{n}x{n}@2x.png')
subprocess.check_call(['iconutil','-c','icns','-o','MicroJet.app/Contents/Resources/AppIcon.icns',d])
P
cat > $A/Contents/Info.plist <<'P'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>MicroJet</string>
<key>CFBundleDisplayName</key><string>MicroJet</string>
<key>CFBundleIdentifier</key><string>local.microjet.simulator</string>
<key>CFBundleExecutable</key><string>MicroJet</string>
<key>CFBundleIconFile</key><string>AppIcon</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>1.0</string>
<key>CFBundleVersion</key><string>1</string>
<key>LSMinimumSystemVersion</key><string>15.0</string>
<key>LSApplicationCategoryType</key><string>public.app-category.simulation-games</string>
<key>LSSupportsGameMode</key><true/>
<key>GCSupportsControllerUserInteraction</key><true/>
<key>NSHighResolutionCapable</key><true/>
<key>NSPrincipalClass</key><string>NSApplication</string>
</dict></plist>
P
codesign --force --sign - $A
touch $A
echo "built $A"
