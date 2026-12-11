# Gaming performance plan

**Keep Ubuntu’s proprietary NVIDIA 580 driver on this GTX 1080.** The installed `580-server` package is already on the right branch and passes live graphics checks. Benchmark the two active composition layers first. Consider Ubuntu’s desktop `nvidia-driver-580` package if you want the desktop-supported package choice or need to troubleshoot a specific game. Both packages currently offer `580.196.07`, so expect similar performance from either package.

## What this machine is running

| Component | Verified on 2026-12-11 |
|---|---|
| Hardware | Ryzen 5 5600X, GeForce GTX 1080 (Pascal, 8 GiB VRAM), 32 GB RAM, 2 TB SATA SSD |
| OS and CPU | Ubuntu 24.04.5 LTS, GA kernel `6.8.0-155-generic`, AMD microcode installed, CPU boost enabled, `acpi-cpufreq` with `schedutil`, balanced power profile |
| NVIDIA | `580.196.07` loaded with Ubuntu prebuilt kernel modules. `nvidia-smi` works, OpenGL uses the GTX 1080 with direct rendering, and the GPU exposes Vulkan 1.4.312. NVIDIA’s 64-bit and 32-bit libraries and Vulkan loaders are installed. |
| Launchers | Native Steam and Lutris, plus Heroic from Flatpak. Heroic’s host-matched NVIDIA GL and GL32 extensions are present. |
| Displays | Xorg and i3. Primary `DP-2` at 2560×1440 / 59.95 Hz and secondary `HDMI-0` at 1920×1080 / 60 Hz. Both outputs have `ForceCompositionPipeline` and `ForceFullCompositionPipeline` enabled in the live NVIDIA MetaMode. |
| picom | i3 loads `~/.config/i3/config`, whose `exec_always` launches `~/Bin/StartupAlways.sh`. That calls `~/Bin/StartPicom.sh`, which starts `~/Opt/picom-animations/build/src/picom` with `~/.config/picom/picom.conf`, GLX, experimental backends, and animations. The config enables VSync and dual Kawase blur and sets `unredir-if-possible = false`. |

NVIDIA identifies 580 as the last Linux branch for Pascal, which requires the proprietary kernel module. Skip 590 and newer, the `-open` variants, NVIDIA’s standalone installer, and driver PPAs for this setup. The local `ubuntu-drivers devices` output marks 470 as recommended. Select 580 explicitly if changing packages because recent DXVK releases require a newer Vulkan driver. Keep Ubuntu’s GA kernel, firmware, and microcode on their regular update track. A different kernel or a Mesa upgrade has no demonstrated gaming benefit here. [NVIDIA’s legacy driver support](https://nvidia.custhelp.com/app/answers/detail/a_id/3142/kw/x79), [NVIDIA kernel module compatibility](https://docs.nvidia.com/datacenter/tesla/driver-installation-guide/610/kernel-modules.html), [Ubuntu’s desktop driver guide](https://ubuntu.com/desktop/docs/en/latest/how-to/graphics/install-nvidia-drivers/), [DXVK driver requirements](https://github.com/doitsujin/dxvk/wiki/Driver-support).

## 1. Record a 1440p baseline

Install MangoHud from Ubuntu for a 64-bit native Steam or Proton test game. Use a game’s built-in benchmark for 32-bit titles if the overlay fails to load. The local package cache offers MangoHud for amd64 only.

```sh
sudo apt update
sudo apt install mangohud
mkdir -p "$HOME/gaming-benchmarks"
```

In the game’s Steam launch options, enter the following. Preserve any existing options so you can restore them after the test.

```text
MANGOHUD_CONFIG=output_folder=/home/christian/gaming-benchmarks mangohud %command%
```

Pick a repeatable scene or built-in benchmark in a game you play often. Warm up once, then run three passes per setting. Use **Left Shift+F2** to start and stop MangoHud logging. Record median average FPS across the three runs, 1% lows if the benchmark reports them, and visible frame-time spikes. Keep the scene, resolution, quality, Proton version, frame cap, VSync, and background workload fixed. For maximum throughput comparisons, use the same uncapped settings throughout, then validate the winner with your normal cap and VSync. At 60 Hz, steady delivery near 16.7 ms per frame is a sensible target. [MangoHud logging and launch options](https://github.com/flightlessmango/MangoHud#hud-configuration).

## 2. Test the two composition settings

1. **Test picom first.** Exit the game, use **Super+Ctrl+P** to stop picom, then relaunch and repeat the baseline. Verify the state with `pgrep -ax picom`. Use the same shortcut again after testing to restore the custom compositor. If the test helps, the shortcut is the easiest per-session gaming control. For an automatic fullscreen trial, back up `~/.config/picom/picom.conf`, set `unredir-if-possible = true;`, and restart picom with `bash ~/Bin/StartPicom.sh`. Confirm that the game actually benefits on the two-monitor layout and check Alt+Tab for flicker. Restore the backup and restart picom if results regress. The fork’s own `man/picom.1.asciidoc` and `src/picom.c` document the fullscreen opaque-window and compositor-bypass conditions.
2. **Test the NVIDIA pipeline separately.** Restore picom to its baseline state. Run the block below in the same graphical terminal, then rerun the benchmark. It uses the current layout from NVIDIA and changes only the two forced-pipeline flags. Keep the terminal open for the restore command. If the modeset blanks the displays, reboot to reload the saved Xorg configuration. Avoid saving the test layout from NVIDIA Settings. [NVIDIA MetaMode syntax and composition flags](https://download.nvidia.com/XFree86/Linux-x86_64/580.126.09/README/configtwinview.html).

   ```sh
   original_mode=$(nvidia-settings -t -q CurrentMetaMode | sed 's/^.* :: //')
   test_mode=$(printf '%s\n' "$original_mode" | sed -E 's/(Force(Full)?CompositionPipeline)=On/\1=Off/g')
   if [ -n "$original_mode" ] && [ "$original_mode" != "$test_mode" ]; then
       nvidia-settings --assign "CurrentMetaMode=$test_mode"
       nvidia-settings -t -q CurrentMetaMode
   fi
   ```

   Restore it after the run with `nvidia-settings --assign "CurrentMetaMode=$original_mode"`. If both tests improve frame pacing individually, test both together and check for tearing in games and on the desktop. Before making a display change persistent, back up `/etc/X11/xorg.conf` and `/etc/X11/xorg.conf.d/xorg.conf`. Xorg reads the main file and the config directory, and the current log shows the MetaMode matching the drop-in. i3 also attempts to run `sudo /usr/bin/nvidia-xconfig` on startup and restart. Account for that writer before editing either file, then verify the effective MetaMode after a fresh login.

## 3. Tune the games that still miss the target

- **Test GameMode in a game with CPU-limited sections.** GameMode is installed. Run `gamemoded -t` from the desktop session, then compare `gamemoderun mangohud %command%` against `mangohud %command%` with the same logging configuration. Check `gamemoded -s` while the game is running. Install `libgamemodeauto0:i386` if a 32-bit native game needs the matching preload library. Keep GameMode per game where it helps. [Feral GameMode usage](https://github.com/FeralInteractive/gamemode#usage).
- **Test Proton per title.** Start with Steam’s default Proton for Windows games. Compare Proton Experimental in the affected title if stable has a rendering or stutter issue. Keep the version that runs the title reliably with the best frame pacing. For Flatpak Heroic, run `flatpak update` after a host NVIDIA version change and confirm the matching extensions with `flatpak --gl-drivers` and `flatpak list --runtime | grep -E 'GL(32)?\.nvidia'`. Then launch one Heroic game. [Valve Proton](https://github.com/ValveSoftware/Proton), [Flatpak graphics extensions](https://docs.flatpak.org/en/latest/extension.html).
- **If GPU utilization stays near maximum during slow scenes**, try the game’s quality upscaling or drop its render scale first. Compare 1440p with 1080p if needed. Lower shadows or volumetrics if they are expensive in that game, and reduce texture quality if VRAM pressure correlates with stutters. Compare the frame-time traces before settling on a sustainable in-game cap. Test these settings separately from the compositor and driver changes.

## 4. Optional switch to Ubuntu’s desktop 580 package

Use this if you want Canonical’s desktop package or have an issue to troubleshoot. Ubuntu’s archive currently has both 580 variants at the same version. The forward APT simulation resolved the swap using prebuilt GA modules and matching i386 packages. It replaced the `580-server` driver stack and retained Steam, the GA kernel, and NVIDIA Container Toolkit. If you use GPU containers, record a known-good workload before the change and rerun it afterward. [Canonical’s NVIDIA package and module instructions](https://ubuntu.com/server/docs/how-to/graphics/install-nvidia-drivers/).

1. Confirm you can enter a text console with **Ctrl+Alt+F3** and log in. Keep the current kernel and its available fallbacks. If the desktop fails later, boot the known GA kernel from GRUB and use the text console. If needed, append `systemd.unit=multi-user.target` to that boot’s kernel command line in GRUB.
2. Refresh APT and simulate the package switch. Check that the selected packages come from Ubuntu Noble, that the removals are limited to the superseded NVIDIA stack, and that the prebuilt module for the intended GA kernel is included.

   ```sh
   sudo apt update
   apt-get -s install nvidia-driver-580 linux-modules-nvidia-580-generic \
       libnvidia-gl-580:i386 libnvidia-compute-580:i386 \
       libnvidia-decode-580:i386 libnvidia-encode-580:i386 libvulkan1:i386
   ```

3. If the simulation checks out, install the same package set in one transaction. Reboot after APT finishes successfully.

   ```sh
   sudo apt install nvidia-driver-580 linux-modules-nvidia-580-generic \
       libnvidia-gl-580:i386 libnvidia-compute-580:i386 \
       libnvidia-decode-580:i386 libnvidia-encode-580:i386 libvulkan1:i386 &&
       sudo reboot
   ```

4. In i3, verify that `nvidia-smi` reports a 580 driver, `glxinfo -B` reports direct rendering on the GTX 1080, and `vulkaninfo --summary` lists the GTX 1080 with the proprietary driver. Check both displays with `xrandr --current`, then launch a Steam Proton game, a 32-bit game if you use one, and a Heroic title. Reuse the baseline to measure the package change. Keep the existing desktop settings fixed during this comparison.
5. If graphics or a required GPU workload regresses, restore the original Ubuntu package family from the graphical terminal or text console and reboot after APT finishes successfully. Recheck the desktop and games before removing any fallback packages.

   ```sh
   sudo apt install nvidia-driver-580-server linux-modules-nvidia-580-server-generic \
       libnvidia-gl-580-server:i386 libnvidia-compute-580-server:i386 \
       libnvidia-decode-580-server:i386 libnvidia-encode-580-server:i386 libvulkan1:i386 &&
       sudo reboot
   ```

Keep changes that improve repeatable frame times or resolve a specific issue without introducing tearing, display instability, or game regressions. Live graphics checks and APT simulations were completed for this plan. Game benchmarks and the package switch remain to be run.
