# Bootable Applications

[One Den graph](bootable-applications.den) builds a live Linux image that opens a single application on Wayland. This example runs **Singularity** as an unprivileged user under Cage. Closing the app restarts the session. Files written to the live overlay disappear at shutdown.

## Run from the Grimoire root

Use an Apple silicon Mac with virtualization, Homebrew QEMU, Python 3.11+, uv, Git, Make, OpenSSH, the project's Rust toolchain with the x86_64-unknown-linux-gnu target and [e-den 0.4.0](https://github.com/bboxy450/bboxy450-den/releases/tag/v0.4.0) on PATH. Allow space for the Rust build and disposable Debian VM. The build downloads dependencies and uses loopback port 28491.

```sh
set -eu
recipe="$PWD/grimoire/bootable-applications/bootable-applications.den"
e-den check "$recipe"
work=$(mktemp -d)
echo "Build directory $work"
git clone --no-checkout https://github.com/bboxy450/bboxy450-singularity.git "$work/source"
cd "$work/source"
git checkout --detach 41892ed48538ba0b2f0e1f578fd9a6245c97c6e2
git submodule update --init --recursive
cmp "$recipe" lab/live/Singularity.den
make live-iso
cd target/live
shasum -a 256 -c Singularity.iso.sha256
cat live-boot.log
```

The byte comparison rejects drift before the build. Make runs the identical graph from the pinned checkout. Its [runner](https://github.com/bboxy450/bboxy450-singularity/blob/41892ed48538ba0b2f0e1f578fd9a6245c97c6e2/lab/live/runner.py) supplies three local ACP profiles to e-den in a temporary home. A bare e-den installation lacks these bindings. No model account is required.

| Step | What to inspect | Failure condition |
| --- | --- | --- |
| Desktop | The cross-compiled executable and Wayland dependency check | Wrong architecture or no Wayland client |
| Image | `Singularity.iso` and its checksum | Missing kernel, live initramfs or root filesystem |
| Boot | `bios.ppm`, `uefi.ppm`, `live-boot.log` and `events.jsonl` | Missing presentation marker or blank display in either virtual USB boot |

For a negative control, change one byte in a **copy** of the recipe. The comparison must fail. Keep the provisioning scripts inside the disposable guest. Follow the [builder shutdown instructions](https://github.com/bboxy450/bboxy450-singularity/blob/41892ed48538ba0b2f0e1f578fd9a6245c97c6e2/lab/live/README.md#build) when finished.

## What was tested

With a prepared Debian base, e-den 0.4.0 completed the three stages. Both read-only QEMU USB boots presented a 1024 × 768 Wayland frame. The first build from an empty cache and physical PC hardware remain unverified. Package versions and timestamps can change the image hash.

The build never writes a physical device. The development image targets x86-64 PCs with Secure Boot off. It has no installer or persistence. Writing it to USB replaces the contents of the selected device.

For another application, change the desktop build, runtime dependencies, Cage command and frame check together in a dedicated checkout. Keep the read-only boot tests. Changing the prompt alone cannot change the fixed commands.
