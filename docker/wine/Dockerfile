# Runs Map-N-Zap under Wine.  See README.md.
FROM ubuntu:24.04

# Map-N-Zap is a 32-bit program, and draws the map through Wine's DirectDraw,
# which needs OpenGL.  Xvfb, xdotool and ImageMagick are for running without a
# display.
RUN dpkg --add-architecture i386 && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        ca-certificates curl imagemagick \
        libgl1:i386 libgl1-mesa-dri:i386 libglx-mesa0:i386 \
        wine wine32:i386 wine64 \
        xauth xdotool xvfb && \
    rm -rf /var/lib/apt/lists/*

# Wine only uses a prefix owned by the current user, and the user must be able
# to write to the mounted package.
ARG UID=1000
RUN userdel --remove ubuntu && useradd --create-home --uid "$UID" cye && \
    install -d -o cye /app && \
    install -d -m 1777 /tmp/.X11-unix
USER cye

# Don't offer to install Mono and Gecko, which Map-N-Zap doesn't use.
ENV WINEDEBUG=-all WINEDLLOVERRIDES="mscoree=;mshtml="

# Microsoft's Visual C++ Redistributable, which includes MFC.  Its installer
# needs a display, so wait for the Wine session started without one to end.
RUN curl -fsSL -o /tmp/vc_redist.x86.exe https://aka.ms/vc14/vc_redist.x86.exe && \
    wineboot --init && wineserver -w && \
    xvfb-run -a wine /tmp/vc_redist.x86.exe /install /quiet /norestart && \
    wineserver -w && \
    test -f ~/.wine/drive_c/windows/syswow64/mfc140.dll && \
    rm /tmp/vc_redist.x86.exe

COPY --chmod=755 entrypoint.sh /usr/local/bin/entrypoint.sh

WORKDIR /app
ENTRYPOINT ["entrypoint.sh"]
CMD ["Map-N-Zap.exe"]
