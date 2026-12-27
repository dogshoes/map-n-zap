### Wine Container

Runs Map-N-Zap on Linux under Wine.  It doesn't include Map-N-Zap itself or build it.  It needs the package directory described in [Running](../../README.md#running), which GitHub Actions provides as a download from each successful Release build.

Build the image from the root of the repository:

    docker build -t map-n-zap-wine --build-arg UID=$(id -u) docker/wine

This downloads and installs Microsoft's Visual C++ Redistributable, which has its own license terms.

#### On your desktop

This needs an X server, or Xwayland.  With the package in a directory named `package`:

    docker run --rm -e DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix -v "$PWD/package:/app" map-n-zap-wine

If the display can't be opened, allow your own user to connect with `xhost +si:localuser:$(id -un)`.

Add a program or a map to the end of the command to open something else:

    ... map-n-zap-wine FlowChart.exe
    ... map-n-zap-wine Map-N-Zap.exe 'Maps\smith.map'

The programs' settings are kept in the container, so leave out `--rm` and use `docker start` to keep them.

Without a robot, the map can stay black until something redraws it.  Minimize and restore the window, or scroll the map.

#### Without a display

Leave out `DISPLAY` to use a virtual display.  xdotool and ImageMagick are included to control the programs and take screenshots:

    docker run -d --rm --name map-n-zap -v "$PWD/package:/app" map-n-zap-wine
    docker exec -e DISPLAY=:99 map-n-zap import -window root /app/screenshot.png
    docker stop map-n-zap
