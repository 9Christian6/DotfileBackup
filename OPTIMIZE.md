# Gaming performance on this PC

**Keep NVIDIA 580. Try gaming with picom off first.** Your GTX 1080 already runs Ubuntu’s proprietary `580-server` 580.196.07 with working OpenGL, Vulkan 1.4, and 32-bit libraries. NVIDIA 580 is the last Linux branch for Pascal. Skip 590+, `-open`, and the 470 recommendation from `ubuntu-drivers`. [NVIDIA’s support matrix](https://nvidia.custhelp.com/app/answers/detail/a_id/3142/kw/x79), [kernel module compatibility](https://docs.nvidia.com/datacenter/tesla/driver-installation-guide/610/kernel-modules.html).

## 1. Benchmark composition

Your i3/Xorg session has picom effects and NVIDIA’s forced composition enabled on both 60 Hz displays. Turning picom off can free rendering time and improve frame pacing or input feel, especially when the GTX 1080 is busy at 1440p. A 60 FPS cap can hide an FPS gain. Watch for tearing.

1. **Baseline.** Run the same fullscreen scene on the primary 1440p display three times after warm-up. Use the built-in benchmark or install `mangohud` from Ubuntu and use `mangohud %command%` in Steam. Compare average FPS, 1% lows when available, and frame-time spikes. Keep VSync and the cap identical for each comparison. [MangoHud](https://github.com/flightlessmango/MangoHud).
2. **Picom off.** Use **Super+Ctrl+P**, repeat the test, then toggle it back. If it helps, use that shortcut for gaming or try `unredir-if-possible = true;` in `~/.config/picom/picom.conf`. Back up the file first and restart with `bash ~/Bin/StartPicom.sh`. This fork can bypass composition for a qualifying fullscreen window. Compare against picom fully off and check for flicker on Alt+Tab.
3. **NVIDIA pipeline off.** With picom back on, open NVIDIA Settings → X Server Display Configuration → Advanced. Temporarily clear **Force Composition Pipeline** and **Force Full Composition Pipeline** for both displays, apply, and benchmark. Restore the settings afterward. If both tests help, try them together. Keep the experiment session-only. Xorg reads two config locations and i3 attempts to run `nvidia-xconfig` on restart. [NVIDIA MetaModes](https://download.nvidia.com/XFree86/Linux-x86_64/580.126.09/README/configtwinview.html).

## 2. Try software modes per game

- Compare ingame fullscreen and borderless at the same resolution. For a game that only offers windowed mode, **Super+F** asks i3 for fullscreen. If pacing still varies, try with the HDMI display disabled temporarily and check whether it helps.
- Compare your normal VSync and cap with VSync off for responsiveness. Use a single frame limiter and aim for stable frame times near **16.7 ms** for 60 FPS. Pick the setting whose tearing and input response you prefer.
- For GPU-bound games, try quality upscaling or a lower render scale. For CPU-bound games, test the installed GameMode with `gamemoded -t` and Steam launch option `gamemoderun %command%`. Compare default Proton with Experimental only for problem titles. Defer Gamescope and a Wayland migration unless you need a specific feature. Gamescope has no candidate in this machine’s APT cache. [GameMode](https://github.com/FeralInteractive/gamemode), [Proton](https://github.com/ValveSoftware/Proton), [Gamescope](https://github.com/ValveSoftware/gamescope).

## 3. Optional desktop driver package

Ubuntu’s desktop `nvidia-driver-580` has the same version as the installed server package, so expect similar performance. Keep the existing GA kernel. APT resolved the switch in simulation, including native Steam’s 32-bit graphics libraries. [Ubuntu’s NVIDIA driver guide](https://ubuntu.com/server/docs/how-to/graphics/install-nvidia-drivers/).

```sh
sudo apt update
apt-get -s install nvidia-driver-580 linux-modules-nvidia-580-generic \
    libnvidia-{gl,compute,decode,encode}-580:i386 libvulkan1:i386
```

If only the old NVIDIA stack is replaced, run the same install command with `sudo apt-get` and omit `-s`, then reboot. Verify `nvidia-smi`, `glxinfo -B`, `vulkaninfo --summary`, and a Steam game. After a driver version change, run `flatpak update` for Heroic and check `flatpak --gl-drivers`. If the switch regresses, repeat the install with `580-server` in each NVIDIA package name from **Ctrl+Alt+F3**, then reboot.

Live graphics and package availability were verified. The gaming comparisons remain to be run.
