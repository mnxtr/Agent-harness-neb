# NEB for native Android

[Production roadmap](ROADMAP.md) · [Architecture proposal](ADR-001.md)

This prototype starts from main at a5361e7. The base tree contained only the top-level README. It described a future Python runtime. No server, model or credentials are required for this demo.

## Run the example

Open the android directory in Android Studio. Use JDK 17, Android SDK 35 and Gradle 8.11.1 installed locally. This initial project has no wrapper. See the [AGP compatibility table](https://developer.android.com/build/releases/agp-8-9-0-release-notes). From this directory run

```sh
gradle :core:check :app:lintDebug :app:assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n dev.neb.demo/.MainActivity
```

The sample targets API 35 for development. Recheck target requirements before any distribution. Use API 26 or higher for the demo.

| Interaction | Expected evidence |
|---|---|
| Try unsupported message.send | BLOCKED, no send or OS prompt |
| Propose and cancel | CANCELLED, checklist stays empty |
| Propose and approve once | VERIFIED, one visible item |
| Recreate Activity | Empty session, no automatic action |

## Embed the local experiment

Copy core into a test project as neb-core, include(":neb-core") in settings.gradle.kts and add implementation(project(":neb-core")) to the app dependencies. Use Java 17. The plain JVM library is callable from Kotlin.

```kotlin
import dev.neb.core.Run

val items = mutableSetOf<String>()
val checklist = object : Run.Checklist {
    override fun add(item: String) { items.add(item) }
    override fun contains(item: String) = item in items
}
val run = Run(Run.ADD, "Review build", checklist)
// Show run.item when run.state() == Run.State.REVIEW.
// Wire only to explicit UI decisions for this run.
val onApprove = { run.decide(true) }
val onCancel = { run.decide(false) }
```

Keep this fixture in memory. The host is trusted. The library cannot authenticate a tap, prevent a malicious host, or guarantee uniqueness across runs. It synchronously calls a fast local adapter. Never attach remote operations, model output callbacks or privileged actions to decide(). VERIFIED means that the adapter observed the requested item afterward. It does not prove a unique insertion.

## Test without Android

With a full JDK 17 from android/

```sh
out=$(mktemp -d)
javac -d "$out" core/src/{main,test}/java/dev/neb/core/*.java
java -cp "$out" dev.neb.core.FlowTest
```

FlowTest is a standalone regression suite wired to Gradle check through verifyFlow. It exercises validation, denial, cancellation, repeated decisions, event snapshots, adapter exceptions and missing evidence. Android build, lint and device behavior need separate verification.
