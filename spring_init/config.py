"""Static configuration: endpoints, protocol details, and UI tuning."""

import os

APP_NAME = "si"
VERSION = "0.1.0"

SERVICE_URL_ENV = "SI_SERVICE_URL"
DEFAULT_SERVICE_URL = "https://start.spring.io"
SERVICE_URL = os.environ.get(SERVICE_URL_ENV, DEFAULT_SERVICE_URL).rstrip("/")

METADATA_ACCEPT = "application/vnd.initializr.v2.3+json"
USER_AGENT = f"{APP_NAME}/{VERSION}"
HTTP_TIMEOUT_SECONDS = 30

FZF_BINARY = "fzf"
FZF_EXIT_NO_MATCH = 1
FZF_EXIT_ABORTED = 130
FZF_HEIGHT = "60%"
FZF_FIELD_SEPARATOR = "\t"
FZF_TABSTOP = "2"
FZF_SHELL = "sh -c"
TEMP_PREFIX = "si-"

BACK_KEY = "q"
BACK_SENTINEL = "<si:back>"

FORMAT_TAG = "format"
FORMAT_PROJECT = "project"
BASE_DIR_PARAM = "baseDir"
EXECUTABLE_MASK = 0o111
UNIX_MODE_SHIFT = 16
# The service ships build wrappers without the executable bit.
WRAPPER_SCRIPTS = ("mvnw", "gradlew")

PACKAGE_SEPARATOR = "."

DEPENDENCIES_PATH = "/dependencies"
DEPENDENCIES_ACCEPT = "application/vnd.initializr.v2.2+json"
BOOT_VERSION_PARAM = "bootVersion"
LANGUAGE_PARAM = "language"
TYPE_FIELD = "type"

MAVEN = "maven"
GRADLE = "gradle"
GRADLE_KOTLIN = "gradle-kotlin"
POM_FILE = "pom.xml"
GRADLE_FILE = "build.gradle"
GRADLE_KOTLIN_FILE = "build.gradle.kts"
BUILD_FILES = ((POM_FILE, MAVEN), (GRADLE_FILE, GRADLE), (GRADLE_KOTLIN_FILE, GRADLE_KOTLIN))
# Initializr project type whose archive holds a reference build file of each kind.
PROJECT_TYPES = {MAVEN: "maven-project", GRADLE: "gradle-project",
                 GRADLE_KOTLIN: "gradle-project-kotlin"}
BOOT_PLUGIN = "org.springframework.boot"
# Coordinate Initializr gives dependencies that only add build plugins.
BUILD_ONLY_COORDINATE = ("org.springframework.boot", "spring-boot")
GROOVY_LANGUAGE = "groovy"
BOOT_PARENT = "spring-boot-starter-parent"
KOTLIN_PLUGIN = "kotlin-maven-plugin"
JAVA_LANGUAGE = "java"
KOTLIN_LANGUAGE = "kotlin"
DEFAULT_INDENT = "\t"

SCAN_MAX_DEPTH = 6
SCAN_SKIPPED_DIRS = frozenset({"target", "build", "node_modules", "src", "out", "bin"})
HIDDEN_PREFIX = "."
