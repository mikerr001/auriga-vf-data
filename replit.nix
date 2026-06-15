{pkgs}: {
  deps = [
    pkgs.zlib
    pkgs.gcc-unwrapped
    pkgs.python3Full
    pkgs.tcl
    pkgs.tk
    pkgs.gtk3
    pkgs.glib
    pkgs.libGL
    pkgs.xorg.libXrender
    pkgs.xorg.libXext
    pkgs.xorg.libX11
    pkgs.xorg.libxcb
  ];
}
