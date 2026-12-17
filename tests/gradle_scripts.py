"""Small Gradle build scripts shared by the Gradle tests, as Initializr writes them."""

GROOVY_PROJECT = """plugins {
    id 'java'
    id 'org.springframework.boot' version '4.2.0'
    id 'io.spring.dependency-management' version '1.1.7'
}

repositories {
    mavenCentral()
}

dependencies {
    implementation 'org.springframework.boot:spring-boot-starter-webmvc'
    implementation project(':shared')  // hand-written, never touched
    implementation 'org.springdoc:springdoc-openapi-starter-webmvc-ui:3.2.1'
    testImplementation 'org.springframework.boot:spring-boot-starter-webmvc-test'
    testRuntimeOnly 'org.junit.platform:junit-platform-launcher'
}

tasks.named('test') {
    useJUnitPlatform()
}
"""

GROOVY_WEB = """plugins {
\tid 'java'
\tid 'org.springframework.boot' version '4.2.0'
}

dependencies {
\timplementation 'org.springframework.boot:spring-boot-starter-webmvc'
\ttestImplementation 'org.springframework.boot:spring-boot-starter-webmvc-test'
\ttestRuntimeOnly 'org.junit.platform:junit-platform-launcher'
}
"""

GROOVY_WEB_CLOUD = """plugins {
\tid 'java'
\tid 'org.springframework.boot' version '4.2.0'
}

ext {
\tset('springCloudVersion', "2026.0.0")
}

dependencies {
\timplementation 'org.springframework.boot:spring-boot-starter-webmvc'
\timplementation 'org.springframework.cloud:spring-cloud-starter-config'
\ttestImplementation 'org.springframework.boot:spring-boot-starter-webmvc-test'
\ttestRuntimeOnly 'org.junit.platform:junit-platform-launcher'
}

dependencyManagement {
\timports {
\t\tmavenBom "org.springframework.cloud:spring-cloud-dependencies:${springCloudVersion}"
\t}
}
"""

KOTLIN_PROJECT = """plugins {
\tkotlin("jvm") version "2.2.0"
\tid("org.springframework.boot") version "4.2.0"
}

repositories {
\tmavenCentral()
}

dependencies {
\timplementation("org.springframework.boot:spring-boot-starter-webmvc")
\ttestImplementation("org.springframework.boot:spring-boot-starter-webmvc-test")
}

tasks.withType<Test> {
\tuseJUnitPlatform()
}
"""

KOTLIN_WEB_CLOUD = """plugins {
\tkotlin("jvm") version "2.2.0"
\tid("org.springframework.boot") version "4.2.0"
\tid("org.graalvm.buildtools.native") version "1.1.18"
}

extra["springCloudVersion"] = "2026.0.0"

dependencies {
\timplementation("org.springframework.boot:spring-boot-starter-webmvc")
\timplementation("org.springframework.cloud:spring-cloud-starter-config")
\ttestImplementation("org.springframework.boot:spring-boot-starter-webmvc-test")
}

dependencyManagement {
\timports {
\t\tmavenBom("org.springframework.cloud:spring-cloud-dependencies:${property("springCloudVersion")}")
\t}
}
"""

KOTLIN_WEB = """plugins {
\tkotlin("jvm") version "2.2.0"
\tid("org.springframework.boot") version "4.2.0"
}

dependencies {
\timplementation("org.springframework.boot:spring-boot-starter-webmvc")
\ttestImplementation("org.springframework.boot:spring-boot-starter-webmvc-test")
}
"""
