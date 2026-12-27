# Sylva Coal & Lumber Extension

A Railroader 0.6+ data mod that extends the Sylva Coal & Lumber spur (`SC1`) eastward to the edge of Scott's Creek.

![Extended Sylva Coal & Lumber trestle reaching the bank of Scott's Creek](docs/sylva-coal-extension.jpg)

## What It Changes

- Extends the Sylva Coal & Lumber wooden coal trestle (`Sve0`) straight east by **18.5 m (60.7 ft)** by moving its dead-end node (`Nmfi`) to the west bank of Scott's Creek (~2.4 m clear of the water's edge).
- Keeps `Sve0` as a single continuous trestle segment so the `Sylva Coal & Lumber SC1` track span (`sc1`) automatically grows from **28.3 m (92.8 ft)** to **46.8 m (153.5 ft)** — enough for **4 standard coal hoppers** instead of 2 — with full Auto Engineer and Train Orders compatibility.
- Leaves `Ni53`, the mainline, and nearby mods (such as Sylva/Whittier Dual Mainline and Sylva Tie) untouched.

## Install

1. Download `SylvaCoalExtension_<version>.zip` (or install with Switchyard).
2. Extract the `SylvaCoalExtension/` folder into `Documents/Railroader/Mods/`.
3. Enable **Sylva Coal & Lumber Extension** on the main menu's Mods screen.

This is a data-only mod — no DLL or experimental unsafe mod setting is required.

## Changelog

### 0.1.1 (2026-12-27)
- Fixed Auto Engineer and Train Orders getting stuck on the extended spur by moving `Nmfi` 18.5 m east instead of appending a second segment and overriding `sc1`. Keeps `Sve0` as a single continuous trestle segment with no mid-span joint.

### 0.1.0 (2026-12-26)
- Initial release: extends Sylva Coal & Lumber (`SC1`) 18.5 m eastward on a wooden coal trestle to the bank of Scott's Creek (~153.5 ft usable spotting length).
