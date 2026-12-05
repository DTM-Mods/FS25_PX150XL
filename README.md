<p align="center">
  <a href="https://github.com/DTM-Mods"><img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/dtm-header.jpg" alt="DTM Mods by PropaineX & Fennell" width="100%"></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/icons/FS25_PX150XL.png" alt="PX150 XL Windrower Pro Edition icon" width="128">
</p>

<h1 align="center">PX150 XL Windrower Pro Edition</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Farming%20Simulator-25-2E6B4F" alt="Farming Simulator 25">
  <a href="https://github.com/DTM-Mods/FS25_PX150XL/releases/latest"><img src="https://img.shields.io/github/v/release/DTM-Mods/FS25_PX150XL?label=version&color=D9A441" alt="Latest version"></a>
  <a href="https://github.com/DTM-Mods"><img src="https://img.shields.io/badge/DTM-Mods-143326" alt="DTM Mods"></a>
</p>

<p align="center">
  <b>A 15.2 m windrower header for the MacDon M1240.</b><br>
  <sub>by PropaineX</sub>
</p>

<p align="center">
  <a href="https://github.com/DTM-Mods/FS25_PX150XL/releases/latest"><img src="https://img.shields.io/badge/Download-latest%20release-D9A441?style=for-the-badge&logo=github&logoColor=143326&labelColor=E9C77A" alt="Download the latest release"></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/features.jpg" alt="Features" width="100%">
</p>

A 15.2 m windrower header for the MacDon M1240, by PropaineX. **Requires the MacDon Pack.**

- 15.2 m working width, 2.45 t
- **25% more yield on alfalfa, clover and field grass, and 10% more on every other crop whose combine leaves no straw on the map** (for example soybean, canola, sorghum); crops that leave straw keep the map's normal amount. Alfalfa and clover can only be cut on maps that let a windrower cut them (for example NF Marsch).
- Sits low when lowered (0.30 m) for a clean cut. After you attach it, it is fitted to the ground once, the first time the windrower is at 1 km/h or less from 0.75 s after attaching, so the rear sits just above it.
- Shop color option ($250): the end-cap stickers and the mounting bracket in any color. Default MacDon Red; PropaineX orange is in the list too.

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/installation.jpg" alt="Installation" width="100%">
</p>

Download `FS25_PX150XL.zip` from the [latest release](https://github.com/DTM-Mods/FS25_PX150XL/releases/latest) and put it in `Documents/My Games/FarmingSimulator2025/mods`, without unzipping or renaming it. In multiplayer, the server and every player need the same version.

<p align="center">
  <img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/license.jpg" alt="License" width="100%">
</p>

MIT, see [LICENSE](LICENSE). Anything here that comes from Farming Simulator 25 or its DLC (models, textures, sounds and other game files) belongs to GIANTS Software and is not covered by it.

<details>
<summary><b>For developers</b>: files, building and tests</summary>

### Project status

Farming Simulator 25 windrower project by PropaineX, for the MacDon M1240. Requires the MacDon Pack.

Current version: **2.9.1.2** (the version is in `modDesc.xml`; the notes below are the history of earlier versions). Working width: 15.2 m. Mass: 2.45 t.

2.5.2.0 corrected the base Vehicle.lua source path and binds multiplayer clearance updates to the current attachment. Offline network lifecycle, native-function and numerical tests pass; live multiplayer remains unverified. Built to Local_testing/FS25_PX150XL.zip only; all 10 runtime entries verified against source, ZIP CRC/layout passed, and all 13 non-GUI TestRunner modules passed (2 GUI modules skipped).

The lowered attachment height is set to **0.30 m**, with a **10 degree lower rotation offset**. The user confirmed this height works in game. The offset is not a measured angle relative to the ground.

This header includes a fixed **25% yield bonus on alfalfa, clover and field grass** (alfalfa/clover only since 2.7.5.0, 15% since 2.7.6.0, field grass added and 25% since 2.8.2.0) and a **10% bonus on every other crop whose combine leaves no straw on the map** (25% in 2.9.0.0, 10% since 2.9.1.0), applied to its own copies of those crops' conversion records; every crop that leaves straw keeps the map's factor. Field grass gets the bonus on top of its grain-row amount. Alfalfa and clover are only cut on maps that add them to the COMBINE_MOWER converter (for example NF Marsch). Other implements retain their existing factors. The bonus has passed Lua isolation and calculation tests; in-game yield testing is pending.

### Files

- Root XML, I3D and DDS files: runtime files and preserved header references.
- `source/`: build tools, integration work, mechanical snapshots and validation reports.
- `previews/`: visual previews and preserved Blender scenes.
- `Bracket_Information/`: mount-kit references and scripts.
- `MECHANICAL_STATUS.md`: detailed project and test history.

### Building

Run `python source/mechanical/package_local.py` to build `FS25_PX150XL.zip` in the sibling profile's `Local_testing` folder. The script collects runtime dependencies and verifies archive integrity and each file against the source. It excludes development files from the ZIP.

The release zip is built by CI (`.github/workflows/build.yml`) and leaves out the files listed in `.modignore`. This repository includes development materials; do not ZIP the entire repository for installation. Referenced base-game files are provided by the game installation.

### Tests

What the mod must do is in `docs/specs/` (numbered requirements). Run the offline tests with `python tests/run_all.py`; they name the requirement IDs they check. The old development tests in `source/validation/` are history; `tests/` replaces them.

Accessories and trim (2.4.0.0): one $250 shop color option uses the full native palette to change both end-cap stickers and the custom MacDon mounting bracket, sockets and upper hitch together; pins and keeper clips stay metallic steel. Default native MacDon Red; PropaineX orange remains selectable. Black model-number stripes, lettering, reel discs and other header materials stay fixed. TestRunner and compiled-model material isolation checks passed; shop interaction not yet tested in game.

Workflow terminology: "build it" approves and integrates changes into the working source/model used for future previews and edits. "Zip it" separately requests packaging. Current visual baseline: `previews/macdon_red_default_v1/macdon_red_default_preview.blend` (native MacDon red trim, corrected right-hand lettering, fixed steel pins and black reel discs); runtime source is authoritative for mechanics and shop configuration.

Lowered clearance (2.5.0.0): the existing 0.30 m / 10-degree configuration remains the reference for the front cutting height. A server-side fit adjusts native lift and pitch together for a 5 cm lowest rear-socket target on the attachment terrain, using temporary copies of the current carrier joint geometry. This runs once per attachment, the first time the windrower is at 1 km/h or less from 750 ms after attaching (it need not be standing still when attached), retains the original setup if no bounded solution exists, and does not continuously track changing terrain. Numerical/lifecycle tests and GIANTS TestRunner pass; physical M1240 behavior and actual clearance still require in-game testing.

Local testing ZIP: 2.5.1.0, 10 runtime files. Includes 2,450 kg mass, showroom placement/stability correction, centered right-end lettering and native MacDon Red default/palette entry. GIANTS TestRunner passes all modules, including EditorCheck and ShaderCheckEditor. ZIP CRC and every entry SHA-256 match source. Physical lowered-clearance and showroom behavior still require in-game verification.

</details>

---

<p align="center">
  <a href="https://github.com/DTM-Mods"><img src="https://raw.githubusercontent.com/DTM-Mods/.github/main/assets/dtm-intro.gif" alt="DTM Mods by PropaineX & Fennell" width="420"></a><br>
  <sub>Part of <a href="https://github.com/DTM-Mods">DTM Mods</a> (Designed To Manage) by PropaineX & Fennell</sub><br><br>
  <a href="https://ko-fi.com/dtmmods"><img src="https://img.shields.io/badge/Ko--fi-support%20DTM%20Mods-1F4D3A?logo=kofi&logoColor=F4F1E8" alt="Support DTM Mods on Ko-fi"></a>
  <a href="https://www.paypal.com/donate/?business=dtmmods%40gmail.com&amp;no_recurring=0&amp;item_name=DTM+Mods&amp;currency_code=USD"><img src="https://img.shields.io/badge/PayPal-donate-1F4D3A?logo=paypal&logoColor=F4F1E8" alt="Donate to DTM Mods with PayPal"></a><br>
  <a href="https://www.youtube.com/@DTMMods"><img src="https://img.shields.io/badge/YouTube-videos-1F4D3A?logo=youtube&logoColor=F4F1E8" alt="DTM Mods on YouTube"></a>
  <a href="https://dtmmods.itch.io"><img src="https://img.shields.io/badge/itch.io-our%20mods-1F4D3A?logo=itchdotio&logoColor=F4F1E8" alt="DTM Mods on itch.io"></a>
  <a href="https://www.kingmods.net/en/profile/dtmmods"><img src="https://img.shields.io/badge/KingMods-our%20mods-1F4D3A" alt="DTM Mods on KingMods"></a>
</p>
