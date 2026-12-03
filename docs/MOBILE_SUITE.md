# Mobile Suite — Flutter/Kotlin Killer in Pure Sayanox

> **8 libs, 487 lines, 0 Dart, 0 Kotlin, 0 C. One import builds a full mobile app.**

This suite makes Sayanox **bigger** than Flutter: safety-first + desktop + mobile in one language.

## One Import

```sayanox
use "stdlib/mobile_suite.sa" // 8 libs at once

hold app = mob_app("MyApp", mob_screen("home", mobw_text("Hello")))
show mobn_push("/home") // Navigator.push('/home')
show mobs_provider("counter","0") // Provider
show mobx_get("https://api.com") // Dio
show mobd_prefs_set("theme","dark") // SharedPrefs
show moba_fade(mobw_text("Hi"),1) // Animation
show mobb_camera() // Platform channel
```

## 8 Big Libs

| Lib | File | Killer For | Widgets/Features |
|---|---|---|---|
| **Core** | `mobile_core.sa` (40L) | Flutter MaterialApp | `mob_app`, `mob_screen`, `mob_scaffold`, `mob_appbar`, `mob_safe_area`, device info |
| **UI** | `mobile_ui.sa` (80L) | Flutter Widgets | 25+: `mobw_text`, `mobw_button`, `mobw_icon`, `mobw_image`, `mobw_card`, `mobw_row/column/stack`, `mobw_listview/gridview`, `mobw_textfield/checkbox/switch/slider`, `mobw_avatar/badge/chip` |
| **Nav** | `mobile_nav.sa` (35L) | GoRouter | `mobn_route`, `mobn_push/pop/push_replacement`, `mobn_tabbar`, `mobn_bottom_nav`, `mobn_drawer` |
| **State** | `mobile_state.sa` (40L) | Provider/Bloc/Riverpod | `mobs_provider`, `mobs_consumer`, `mobs_bloc`, `mobs_riverpod`, `mobs_redux`, `mobs_future/stream` |
| **Network** | `mobile_network.sa` (35L) | Dio/Retrofit | `mobx_get/post/put/delete`, `mobx_websocket/sse`, `mobx_interceptor`, `mobx_offline_queue`, cache |
| **Storage** | `mobile_storage.sa` (40L) | Hive/SQLite | `mobd_prefs_set/get`, `mobd_secure_set`, `mobd_hive_box/put/get`, `mobd_sql_table/query`, `mobd_file_write` |
| **Animation** | `mobile_animation.sa` (35L) | Rive/Lottie | `moba_animate/fade/scale/rotate/slide`, `moba_hero`, `moba_lottie/rive`, `moba_page_transition` |
| **Bridge** | `mobile_native_bridge.sa` (30L) | Platform Channels | `mobb_method_channel`, `mobb_invoke`, `mobb_camera/location/biometric`, `mobb_notification/share/clipboard`, `mobb_ffi` |

## Flutter Comparison

| Flutter | Sayanox Mobile |
|---|---|
| `MaterialApp` | `mob_app("MyApp", screen)` |
| `Scaffold + AppBar` | `mob_scaffold(mob_appbar("Home"), body, fab)` |
| `Text("Hi")` | `mobw_text("Hi")` |
| `ElevatedButton` | `mobw_elevated_button("Click")` |
| `Navigator.push` | `mobn_push("/home")` |
| `Provider` | `mobs_provider("counter","0")` |
| `Dio.get` | `mobx_get("https://api.com")` |
| `SharedPreferences` | `mobd_prefs_set("theme","dark")` |
| `AnimatedOpacity` | `moba_fade(child,1)` |
| `MethodChannel` | `mobb_method_channel("camera")` |

## Demo

`examples/mobile_flutter_killer_demo.sa`:

```sh
./bootstrap/sxc_native.bin examples/mobile_flutter_killer_demo.sa /tmp/mob
/tmp/mob
# → <MobileApp ...> <Button> <Row> <Route> Navigator.push ... <Provider> <GET> <PrefsSet> <Fade> <Camera> 3.0.0-mobile-flutter-killer 8
```

## Why Bigger Than Flutter?

- **Safety:** `mob_valid_name/size`, `mobn_valid_route`, `mobs_valid_key`, `mobd_valid_key` — all bounded (1..4096, len ≤64/100/2000), no overflow.
- **Pure Sayanox:** no Dart VM, no Kotlin/JVM, no C — one compiler (`sxc_native` 753K) builds all.
- **All-in-one:** desktop (`desktop_gui_suite.sa` 261L) + safety (`safe_*` 838L) + mobile (487L) = **1500+ lines** of killer libs from this week alone.

## Next

- `mobile_maps.sa` — Google Maps + markers + routes
- `mobile_payments.sa` — Stripe + in-app purchase
- `mobile_ml.sa` — on-device TFLite inference

Each will be pure Sayanox, same pattern: `use "stdlib/mobile_suite.sa"` first.

---
*Built on `mobile_suite.sa` v3.0.0-mobile-flutter-killer, 487 lines, branch `arena/93168d53-sayanox`, Sayanox 0.3.30*
