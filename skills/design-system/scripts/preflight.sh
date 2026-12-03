#!/bin/sh
# Checks what the design-system skill needs, before anything else runs. macOS and Linux;
# Windows uses preflight.ps1. Needs nothing but a POSIX shell.
#
#   sh preflight.sh
#
# Prints one line per requirement. Ends with
#   READY python=<command> browser=<path>    (exit 0)
# or NOT READY, after an install command for each missing item (exit 1).
# Node is not needed. Safari can't run the headless render check, so it doesn't count.

os=$(uname -s)
missing=0
say() { printf '  %-8s %s\n' "$1" "$2"; }

# which Linux family, for install commands
distro=""
if [ "$os" = Linux ] && [ -r /etc/os-release ]; then
  distro=$(. /etc/os-release; echo "$ID $ID_LIKE")
fi
pkg_cmd() {  # pkg_cmd <python|chromium>
  case "$distro" in
    *ubuntu*) [ "$1" = chromium ] && echo "sudo snap install chromium" || echo "sudo apt install python3" ;;
    *debian*) [ "$1" = chromium ] && echo "sudo apt install chromium" || echo "sudo apt install python3" ;;
    *fedora*|*rhel*|*centos*) [ "$1" = chromium ] && echo "sudo dnf install chromium" || echo "sudo dnf install python3" ;;
    *arch*) [ "$1" = chromium ] && echo "sudo pacman -S chromium" || echo "sudo pacman -S python" ;;
    *alpine*) [ "$1" = chromium ] && echo "sudo apk add chromium" || echo "sudo apk add python3" ;;
    *suse*) [ "$1" = chromium ] && echo "sudo zypper install chromium" || echo "sudo zypper install python3" ;;
    *) [ "$1" = chromium ] && echo "install Chromium or Google Chrome with your package manager" || echo "install Python 3.9 or newer with your package manager" ;;
  esac
}

case "$os" in Darwin) label="macOS" ;; Linux) label="Linux" ;; *) label="$os" ;; esac
echo "design-system requirements ($label)"

# ---- Python 3.9+ (standard library only: nothing to pip install)
PY=""
for c in python3 python; do
  p=$(command -v "$c" 2>/dev/null) || continue
  # macOS: /usr/bin/python3 is only a stub until the Command Line Tools are installed,
  # and running it opens an installer dialog, so don't run it
  if [ "$os" = Darwin ] && [ "$p" = /usr/bin/python3 ] && ! xcode-select -p >/dev/null 2>&1; then continue; fi
  if "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then PY=$p; break; fi
done
if [ -n "$PY" ]; then
  say ok "Python $("$PY" -c 'import platform; print(platform.python_version())') ($PY)"
else
  missing=1
  say MISSING "Python 3.9 or newer"
  if [ "$os" = Darwin ]; then
    say "" "install: xcode-select --install   (Apple's command-line tools, which include Python)"
    command -v brew >/dev/null 2>&1 && say "" "     or: brew install python"
  else
    say "" "install: $(pkg_cmd python)"
  fi
fi

# ---- a browser that can render headless: Chromium family first, then Firefox
BROWSER=""
if [ -n "$DS_BROWSER" ] && [ -x "$DS_BROWSER" ]; then BROWSER=$DS_BROWSER; fi
if [ -z "$BROWSER" ] && [ "$os" = Darwin ]; then
  for d in /Applications "$HOME/Applications"; do
    for app in "Google Chrome.app/Contents/MacOS/Google Chrome" "Chromium.app/Contents/MacOS/Chromium" \
               "Microsoft Edge.app/Contents/MacOS/Microsoft Edge" "Brave Browser.app/Contents/MacOS/Brave Browser" \
               "Firefox.app/Contents/MacOS/firefox"; do
      if [ -z "$BROWSER" ] && [ -x "$d/$app" ]; then BROWSER="$d/$app"; fi
    done
  done
fi
if [ -z "$BROWSER" ]; then
  for n in google-chrome google-chrome-stable chromium chromium-browser microsoft-edge microsoft-edge-stable brave-browser firefox firefox-esr; do
    p=$(command -v "$n" 2>/dev/null) && { BROWSER=$p; break; }
  done
fi
if [ -n "$BROWSER" ]; then
  say ok "browser: $BROWSER"
else
  missing=1
  if [ "$os" = Darwin ]; then
    say MISSING "a Chromium browser (only Safari found; Safari can't render headless)"
    if command -v brew >/dev/null 2>&1; then
      say "" "install: brew install --cask google-chrome"
      say "" "     or: download Google Chrome from https://www.google.com/chrome/"
    else
      say "" "install: download Google Chrome from https://www.google.com/chrome/"
    fi
  else
    say MISSING "a Chromium browser (Chrome, Chromium, Edge or Brave) or Firefox"
    say "" "install: $(pkg_cmd chromium)"
  fi
fi

# ---- network: the build downloads fonts (Google Fonts), icons and React (jsDelivr)
if command -v curl >/dev/null 2>&1; then
  if curl -fsI --max-time 8 https://cdn.jsdelivr.net/npm/react@18.3.1/package.json >/dev/null 2>&1; then
    say ok "network: jsDelivr reachable"
  else
    say WARNING "network: can't reach cdn.jsdelivr.net; fonts, icons and React download during the build (check the connection or proxy)"
  fi
fi
say ok "Node: not needed"

if [ "$missing" -eq 0 ]; then
  echo "READY python=$PY browser=$BROWSER"
else
  echo "NOT READY: install what's missing above, then run this check again."
  exit 1
fi
