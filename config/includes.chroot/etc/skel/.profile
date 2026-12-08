# Pianist: tty1'de oturum açınca masaüstünü doğrudan başlat (ekran yöneticisi yok = daha az RAM)
if [ -n "$BASH_VERSION" ] && [ -f "$HOME/.bashrc" ]; then
    . "$HOME/.bashrc"
fi
PATH="$HOME/.local/bin:$PATH"

if [ -z "$DISPLAY" ] && [ "$(tty)" = "/dev/tty1" ]; then
    exec startx -- -nolisten tcp >/dev/null 2>&1
fi
