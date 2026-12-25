plugins { id("com.android.application") version "8.9.2" }
android {
    namespace = "dev.neb.demo"
    compileSdk = 35
    defaultConfig {
        applicationId = "dev.neb.demo"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0-dev"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
dependencies { implementation(project(":core")) }
